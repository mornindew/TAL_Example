const fs = require('fs');

// Load test data
const architecture = JSON.parse(fs.readFileSync('microservices-architecture.json', 'utf8'));
const apiSpecs = JSON.parse(fs.readFileSync('api-specifications.json', 'utf8'));
const dependencies = JSON.parse(fs.readFileSync('service-dependencies.json', 'utf8'));
const techStack = JSON.parse(fs.readFileSync('technology-stack.json', 'utf8'));
const businessRules = JSON.parse(fs.readFileSync('business-rules-mapping.json', 'utf8'));
const security = JSON.parse(fs.readFileSync('security-specification.json', 'utf8'));
const events = JSON.parse(fs.readFileSync('event-architecture.json', 'utf8'));
const migration = JSON.parse(fs.readFileSync('migration-strategy.json', 'utf8'));
const operations = JSON.parse(fs.readFileSync('operational-specification.json', 'utf8'));

let passed = 0;
let failed = 0;

function test(description, testFn) {
  try {
    testFn();
    console.log(`✅ ${description}`);
    passed++;
  } catch (error) {
    console.log(`❌ ${description}: ${error.message}`);
    failed++;
  }
}

function expect(actual) {
  return {
    toBeDefined: () => {
      if (actual === undefined) throw new Error('Expected value to be defined');
    },
    toBe: (expected) => {
      if (actual !== expected) throw new Error(`Expected ${actual} to be ${expected}`);
    },
    toContain: (expected) => {
      if (!actual || !actual.includes(expected)) throw new Error(`Expected ${JSON.stringify(actual)} to contain ${expected}`);
    },
    toEqual: (expected) => {
      if (JSON.stringify(actual) !== JSON.stringify(expected)) throw new Error(`Expected ${JSON.stringify(actual)} to equal ${JSON.stringify(expected)}`);
    }
  };
}

console.log('🧪 Running Microservices Architecture Tests\n');

// Service Boundaries Tests
console.log('📋 Service Boundaries Definition');

test('should define authentication service with correct responsibilities', () => {
  const authService = architecture.services.find(s => s.name === 'authentication');
  expect(authService).toBeDefined();
  expect(authService.responsibilities).toContain('Card validation');
  expect(authService.responsibilities).toContain('PIN verification');
  expect(authService.talModules).toContain('CARDPIN.TAL');
});

test('should define account service with correct responsibilities', () => {
  const accountService = architecture.services.find(s => s.name === 'account');
  expect(accountService).toBeDefined();
  expect(accountService.responsibilities).toContain('Account data management');
  expect(accountService.talModules).toContain('DBACCESS.TAL');
});

test('should define transaction service with correct responsibilities', () => {
  const transactionService = architecture.services.find(s => s.name === 'transaction');
  expect(transactionService).toBeDefined();
  expect(transactionService.responsibilities).toContain('Financial transaction processing');
  expect(transactionService.talModules).toContain('TRANSACT.TAL');
});

test('should define audit service with correct responsibilities', () => {
  const auditService = architecture.services.find(s => s.name === 'audit');
  expect(auditService).toBeDefined();
  expect(auditService.responsibilities).toContain('Transaction logging');
  expect(auditService.talModules).toContain('LOGGER.TAL');
});

// API Contracts Tests
console.log('\n📋 API Contracts Specification');

test('should have OpenAPI 3.0 specifications for all services', () => {
  const requiredServices = ['authentication', 'account', 'transaction', 'audit'];
  requiredServices.forEach(serviceName => {
    expect(apiSpecs[serviceName]).toBeDefined();
    expect(apiSpecs[serviceName].openapi).toBe('3.0.3');
  });
});

test('should define authentication endpoints matching TAL operations', () => {
  expect(apiSpecs.authentication.paths['/auth/card-insert']).toBeDefined();
  expect(apiSpecs.authentication.paths['/auth/pin-verify']).toBeDefined();
});

test('should define transaction endpoints with business rules', () => {
  expect(apiSpecs.transaction.paths['/transactions/withdraw']).toBeDefined();
  expect(apiSpecs.transaction.paths['/transactions/deposit']).toBeDefined();
  expect(apiSpecs.transaction.paths['/transactions/transfer']).toBeDefined();
  
  const withdrawSchema = apiSpecs.transaction.components.schemas.WithdrawRequest;
  expect(withdrawSchema.properties.amount.maximum).toBe(1000.00);
});

// Data Ownership Tests
console.log('\n📋 Data Ownership and Dependencies');

test('should map data ownership correctly', () => {
  expect(dependencies.dataOwnership['Account Records']).toBe('Account Service');
  expect(dependencies.dataOwnership['Session State']).toBe('Authentication Service');
  expect(dependencies.dataOwnership['Transaction History']).toBe('Transaction Service');
  expect(dependencies.dataOwnership['Audit Logs']).toBe('Audit Service');
});

test('should define service dependencies without circular references', () => {
  // Authentication service should not depend on transaction service
  const authDeps = dependencies.serviceDependencies['Authentication Service'];
  expect(authDeps).toBeDefined();
  if (authDeps.includes('Transaction Service')) {
    throw new Error('Authentication Service should not depend on Transaction Service');
  }
  
  // Audit service should not have dependencies
  const auditDeps = dependencies.serviceDependencies['Audit Service'];
  expect(auditDeps).toEqual([]);
});

// Technology Stack Tests
console.log('\n📋 Technology Stack Selection');

test('should specify Java Spring Boot as recommended framework', () => {
  expect(techStack.recommended.framework).toBe('Spring Boot 3.x');
  expect(techStack.recommended.platform).toBe('Java');
});

test('should include all required technology components', () => {
  const required = ['framework', 'database', 'messageBroker', 'apiGateway'];
  required.forEach(component => {
    expect(techStack.recommended[component]).toBeDefined();
  });
});

// Business Rules Tests
console.log('\n📋 Business Logic Preservation');

test('should preserve TAL transaction limits', () => {
  expect(businessRules.limits.withdrawal.max).toBe(1000.00);
  expect(businessRules.limits.deposit.max).toBe(50000.00);
  expect(businessRules.limits.transfer.max).toBe(25000.00);
  expect(businessRules.limits.pinAttempts.max).toBe(3);
});

test('should maintain ACID transaction guarantees', () => {
  expect(businessRules.transactionGuarantees.atomicity).toBe(true);
  expect(businessRules.transactionGuarantees.consistency).toBe(true);
  expect(businessRules.transactionGuarantees.isolation).toBe(true);
  expect(businessRules.transactionGuarantees.durability).toBe(true);
});

test('should map all critical TAL procedures', () => {
  const criticalProcedures = ['VERIFY_PIN', 'DEBIT_ACCOUNT', 'CREDIT_ACCOUNT', 'TRANSFER_FUNDS'];
  criticalProcedures.forEach(procedure => {
    expect(businessRules.procedureMapping[procedure]).toBeDefined();
    expect(businessRules.procedureMapping[procedure].service).toBeDefined();
  });
});

// Security Tests
console.log('\n📋 Security and Compliance');

test('should define authentication mechanisms', () => {
  expect(security.authentication.serviceToService).toBe('JWT');
  expect(security.authentication.externalAPI).toBe('OAuth2');
  expect(security.authentication.interService).toBe('mTLS');
});

test('should specify data protection requirements', () => {
  expect(security.dataProtection.encryptionAtRest).toBe(true);
  expect(security.dataProtection.pciCompliance).toBe(true);
  expect(security.pinVerification.hsmIntegration).toBe(true);
});

// Event Architecture Tests
console.log('\n📋 Event-Driven Architecture');

test('should define domain events for major operations', () => {
  const expectedEvents = ['CardInserted', 'PinVerified', 'SessionStarted', 'TransactionCompleted'];
  expectedEvents.forEach(event => {
    expect(events.domainEvents).toContain(event);
  });
});

test('should organize events into Kafka topics', () => {
  expect(events.topics['atm.authentication.events']).toBeDefined();
  expect(events.topics['atm.transaction.events']).toBeDefined();
  expect(events.topics['atm.audit.events']).toBeDefined();
});

// Migration Strategy Tests
console.log('\n📋 Migration Strategy');

test('should define strangler fig pattern implementation', () => {
  expect(migration.phases[0].name).toBe('Strangler Fig Pattern');
  expect(migration.phases[0].steps).toContain('Deploy API Gateway');
});

test('should include data migration strategy', () => {
  const dataMigrationPhase = migration.phases.find(p => p.name === 'Data Migration');
  expect(dataMigrationPhase).toBeDefined();
  expect(dataMigrationPhase.steps).toContain('Set up dual-write pattern');
});

// Operational Readiness Tests
console.log('\n📋 Operational Readiness');

test('should define monitoring requirements', () => {
  expect(operations.monitoring.metrics).toBeDefined();
  expect(operations.monitoring.logging).toBeDefined();
  expect(operations.monitoring.tracing).toBeDefined();
});

test('should specify deployment architecture', () => {
  expect(operations.deployment.orchestration).toBe('Kubernetes');
  expect(operations.scalability.horizontalScaling).toBe(true);
});

console.log(`\n📊 Test Results: ${passed} passed, ${failed} failed`);

if (failed === 0) {
  console.log('🎉 All tests passed! Architecture design is valid.');
} else {
  console.log('⚠️  Some tests failed. Please review the architecture design.');
  process.exit(1);
}