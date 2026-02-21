/**
 * Attack Script for TicketMaster Concurrency Lab
 * 
 * This script sends 50 simultaneous POST requests to the /api/buy endpoint
 * to test the Optimistic Concurrency Control mechanism.
 * 
 * Usage:
 *   1. Start the server with: docker-compose up
 *   2. Create an event first using the API
 *   3. Run this script: node attack.js
 * 
 * The script logs how many requests succeeded and how many failed due to 
 * concurrency conflicts, proving the locking mechanism works.
 */

const API_URL = process.env.API_URL || 'http://localhost:5000';
const TOTAL_REQUESTS = 50;

// Event configuration - modify these to match your test event
const EVENT_ID = process.env.EVENT_ID || '699966ab3962eb90657e1d84';
const USER_ID_PREFIX = 'user-';

async function createTestEvent() {
  try {
    const response = await fetch(`${API_URL}/api/events`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        name: 'Concert Test Event',
        date: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString(), // 7 days from now
        venue: 'Test Venue',
        totalTickets: 10, // Small number to ensure conflicts occur
        price: 100
      })
    });
    
    const data = await response.json();
    if (data.success) {
      console.log('✅ Test event created:', data.data._id);
      return data.data._id;
    } else {
      console.error('❌ Failed to create test event:', data.error);
      return null;
    }
  } catch (error) {
    console.error('❌ Error creating test event:', error.message);
    return null;
  }
}

async function buyTicket(eventId, userId, quantity = 1) {
  try {
    const response = await fetch(`${API_URL}/api/buy`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        eventId,
        userId,
        quantity
      })
    });

    const data = await response.json();

    if (response.status === 201 && data.success) {
      return { success: true, data };
    } else if (response.status === 409) {
      return { success: false, error: 'CONCURRENCY_CONFLICT', details: data };
    } else {
      return { success: false, error: data.error || 'Unknown error', status: response.status };
    }
  } catch (error) {
    return { success: false, error: error.message };
  }
}

async function runAttack(eventId) {
  console.log('\n========================================');
  console.log('🚀 Starting Concurrency Attack Test');
  console.log('========================================\n');
  console.log(`📊 Configuration:`);
  console.log(`   - Target API: ${API_URL}`);
  console.log(`   - Event ID: ${eventId}`);
  console.log(`   - Total Requests: ${TOTAL_REQUESTS}`);
  console.log(`   - Quantity per request: 1`);
  console.log('\n⏳ Sending requests...\n');

  const startTime = Date.now();

  // Create an array of promises for simultaneous requests
  const requests = [];
  for (let i = 0; i < TOTAL_REQUESTS; i++) {
    const userId = `${USER_ID_PREFIX}${i}`;
    requests.push(buyTicket(eventId, userId, 1));
  }

  // Execute all requests simultaneously using Promise.all
  const results = await Promise.all(requests);

  const endTime = Date.now();
  const duration = endTime - startTime;

  // Analyze results
  let successCount = 0;
  let conflictCount = 0;
  let otherErrorCount = 0;
  const errors = [];

  results.forEach((result, index) => {
    if (result.success) {
      successCount++;
    } else if (result.error === 'CONCURRENCY_CONFLICT') {
      conflictCount++;
      errors.push({ index: index + 1, error: result.error, details: result.details });
    } else {
      otherErrorCount++;
      errors.push({ index: index + 1, error: result.error });
    }
  });

  // Print results
  console.log('========================================');
  console.log('📈 RESULTS');
  console.log('========================================');
  console.log(`\n✅ Successful purchases: ${successCount}`);
  console.log(`⚠️  Concurrency conflicts: ${conflictCount}`);
  console.log(`❌ Other errors: ${otherErrorCount}`);
  console.log(`\n⏱️  Total time: ${duration}ms`);
  console.log(`📊 Requests per second: ${(TOTAL_REQUESTS / (duration / 1000)).toFixed(2)}`);

  // Verify the results
  console.log('\n========================================');
  console.log('🔍 VERIFICATION');
  console.log('========================================');
  
  if (successCount > 0 && conflictCount > 0) {
    console.log('✅ SUCCESS: The Optimistic Concurrency Control is working!');
    console.log(`   - ${successCount} request(s) succeeded`);
    console.log(`   - ${conflictCount} request(s) were properly rejected due to version conflicts`);
  } else if (successCount === TOTAL_REQUESTS) {
    console.log('⚠️  WARNING: All requests succeeded - this might indicate the locking is not working');
  } else if (conflictCount === TOTAL_REQUESTS) {
    console.log('⚠️  WARNING: All requests failed - check if the event has available tickets');
  }

  // Show event status
  try {
    const eventResponse = await fetch(`${API_URL}/api/event/${eventId}`);
    const eventData = await eventResponse.json();
    if (eventData.success) {
      console.log(`\n📋 Final Event Status:`);
      console.log(`   - Event: ${eventData.data.name}`);
      console.log(`   - Available Tickets: ${eventData.data.availableTickets}`);
      console.log(`   - Total Tickets: ${eventData.data.totalTickets}`);
    }
  } catch (error) {
    console.error('Error fetching event status:', error.message);
  }

  console.log('\n========================================\n');

  // Show sample errors if any
  if (errors.length > 0 && errors.length <= 5) {
    console.log('📝 Sample Errors:');
    errors.forEach(err => {
      console.log(`   Request ${err.index}: ${err.error}`);
    });
    console.log('');
  }
}

async function main() {
  let eventId = EVENT_ID;

  // If no event ID provided, create a test event
  if (!eventId || eventId === 'YOUR_EVENT_ID_HERE') {
    console.log('No EVENT_ID provided. Creating a test event...\n');
    eventId = await createTestEvent();
    
    if (!eventId) {
      console.error('❌ Could not create test event. Please check if the server is running.');
      console.log(`   Make sure the server is running at: ${API_URL}`);
      process.exit(1);
    }
    
    console.log(`\n📌 Use this event ID for future runs: ${eventId}`);
    console.log(`   Export it with: set EVENT_ID=${eventId}\n`);
  }

  // Run the attack
  await runAttack(eventId);
}

// Run the main function
main().catch(error => {
  console.error('❌ Fatal error:', error);
  process.exit(1);
});
