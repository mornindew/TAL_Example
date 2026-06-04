package com.atm.auth.event;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;
import java.util.UUID;

/**
 * Event Publisher
 * 
 * Publishes domain events to Kafka topics for event-driven architecture.
 * Replaces the audit logging from TAL LOGGER.TAL with modern event streaming.
 */
@Component
public class EventPublisher {
    
    private static final String AUTH_EVENTS_TOPIC = "atm.authentication.events";
    private static final String AUDIT_EVENTS_TOPIC = "atm.audit.events";
    
    @Autowired
    private KafkaTemplate<String, String> kafkaTemplate;
    
    @Autowired
    private ObjectMapper objectMapper;
    
    /**
     * Publish card inserted event
     */
    public void publishCardInserted(String accountId, Integer terminalId) {
        CardInsertedEvent event = new CardInsertedEvent();
        event.setEventId(UUID.randomUUID().toString());
        event.setEventType("CardInserted");
        event.setAccountId(accountId);
        event.setTerminalId(terminalId);
        event.setTimestamp(LocalDateTime.now());
        
        publishEvent(AUTH_EVENTS_TOPIC, event);
        publishEvent(AUDIT_EVENTS_TOPIC, event); // Also send to audit
    }
    
    /**
     * Publish PIN verified event
     */
    public void publishPinVerified(String accountId, Integer terminalId) {
        PinVerifiedEvent event = new PinVerifiedEvent();
        event.setEventId(UUID.randomUUID().toString());
        event.setEventType("PinVerified");
        event.setAccountId(accountId);
        event.setTerminalId(terminalId);
        event.setTimestamp(LocalDateTime.now());
        
        publishEvent(AUTH_EVENTS_TOPIC, event);
        publishEvent(AUDIT_EVENTS_TOPIC, event);
    }
    
    /**
     * Publish session started event
     */
    public void publishSessionStarted(String sessionId, String accountId) {
        SessionStartedEvent event = new SessionStartedEvent();
        event.setEventId(UUID.randomUUID().toString());
        event.setEventType("SessionStarted");
        event.setSessionId(sessionId);
        event.setAccountId(accountId);
        event.setTimestamp(LocalDateTime.now());
        
        publishEvent(AUTH_EVENTS_TOPIC, event);
        publishEvent(AUDIT_EVENTS_TOPIC, event);
    }
    
    /**
     * Publish PIN failed event
     */
    public void publishPinFailed(String accountId, Integer attemptNumber) {
        PinFailedEvent event = new PinFailedEvent();
        event.setEventId(UUID.randomUUID().toString());
        event.setEventType("PinFailed");
        event.setAccountId(accountId);
        event.setAttemptNumber(attemptNumber);
        event.setTimestamp(LocalDateTime.now());
        
        publishEvent(AUTH_EVENTS_TOPIC, event);
        publishEvent(AUDIT_EVENTS_TOPIC, event);
    }
    
    /**
     * Publish account locked event
     */
    public void publishAccountLocked(String accountId, Integer terminalId) {
        AccountLockedEvent event = new AccountLockedEvent();
        event.setEventId(UUID.randomUUID().toString());
        event.setEventType("AccountLocked");
        event.setAccountId(accountId);
        event.setTerminalId(terminalId);
        event.setReason("MAX_PIN_ATTEMPTS_EXCEEDED");
        event.setTimestamp(LocalDateTime.now());
        
        publishEvent(AUTH_EVENTS_TOPIC, event);
        publishEvent(AUDIT_EVENTS_TOPIC, event);
    }
    
    /**
     * Publish session ended event
     */
    public void publishSessionEnded(String sessionId, String accountId) {
        SessionEndedEvent event = new SessionEndedEvent();
        event.setEventId(UUID.randomUUID().toString());
        event.setEventType("SessionEnded");
        event.setSessionId(sessionId);
        event.setAccountId(accountId);
        event.setTimestamp(LocalDateTime.now());
        
        publishEvent(AUTH_EVENTS_TOPIC, event);
        publishEvent(AUDIT_EVENTS_TOPIC, event);
    }
    
    /**
     * Generic event publishing method
     */
    private void publishEvent(String topic, Object event) {
        try {
            String eventJson = objectMapper.writeValueAsString(event);
            kafkaTemplate.send(topic, eventJson);
        } catch (JsonProcessingException e) {
            // Log error but don't fail the business operation
            // In production, this might trigger alerts
            throw new EventPublishingException("Failed to publish event", e);
        }
    }
    
    // Event DTOs
    public static class CardInsertedEvent {
        private String eventId;
        private String eventType;
        private String accountId;
        private Integer terminalId;
        private LocalDateTime timestamp;
        
        // Getters and setters
        public String getEventId() { return eventId; }
        public void setEventId(String eventId) { this.eventId = eventId; }
        
        public String getEventType() { return eventType; }
        public void setEventType(String eventType) { this.eventType = eventType; }
        
        public String getAccountId() { return accountId; }
        public void setAccountId(String accountId) { this.accountId = accountId; }
        
        public Integer getTerminalId() { return terminalId; }
        public void setTerminalId(Integer terminalId) { this.terminalId = terminalId; }
        
        public LocalDateTime getTimestamp() { return timestamp; }
        public void setTimestamp(LocalDateTime timestamp) { this.timestamp = timestamp; }
    }
    
    public static class PinVerifiedEvent {
        private String eventId;
        private String eventType;
        private String accountId;
        private Integer terminalId;
        private LocalDateTime timestamp;
        
        // Getters and setters (similar pattern)
        public String getEventId() { return eventId; }
        public void setEventId(String eventId) { this.eventId = eventId; }
        
        public String getEventType() { return eventType; }
        public void setEventType(String eventType) { this.eventType = eventType; }
        
        public String getAccountId() { return accountId; }
        public void setAccountId(String accountId) { this.accountId = accountId; }
        
        public Integer getTerminalId() { return terminalId; }
        public void setTerminalId(Integer terminalId) { this.terminalId = terminalId; }
        
        public LocalDateTime getTimestamp() { return timestamp; }
        public void setTimestamp(LocalDateTime timestamp) { this.timestamp = timestamp; }
    }
    
    // Additional event classes would follow similar pattern...
    
    public static class EventPublishingException extends RuntimeException {
        public EventPublishingException(String message, Throwable cause) {
            super(message, cause);
        }
    }
}