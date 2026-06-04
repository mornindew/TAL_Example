package com.atm.auth.service;

import com.atm.auth.dto.*;
import com.atm.auth.entity.Session;
import com.atm.auth.repository.SessionRepository;
import com.atm.auth.client.AccountServiceClient;
import com.atm.auth.client.HsmClient;
import com.atm.auth.event.EventPublisher;
import com.atm.auth.exception.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.UUID;

/**
 * Authentication Service
 * 
 * Core business logic for ATM authentication operations.
 * Maintains session state and integrates with external services.
 */
@Service
@Transactional
public class AuthenticationService {
    
    private static final int MAX_PIN_ATTEMPTS = 3;
    
    @Autowired
    private SessionRepository sessionRepository;
    
    @Autowired
    private AccountServiceClient accountServiceClient;
    
    @Autowired
    private HsmClient hsmClient;
    
    @Autowired
    private EventPublisher eventPublisher;
    
    /**
     * Process card insertion
     * Equivalent to TAL PROC PROCESS_CARD_INSERT
     */
    public CardInsertResponse processCardInsert(CardInsertRequest request) {
        // Validate account exists via Account Service
        AccountInfo accountInfo = accountServiceClient.getAccount(request.getAccountId());
        if (accountInfo == null) {
            throw new AccountNotFoundException("Account not found: " + request.getAccountId());
        }
        
        // Check account status
        if ("LOCKED".equals(accountInfo.getStatus()) || "CLOSED".equals(accountInfo.getStatus())) {
            throw new AccountLockedException("Account is locked or closed");
        }
        
        // Create new session
        Session session = new Session();
        session.setSessionId(UUID.randomUUID().toString());
        session.setAccountId(request.getAccountId());
        session.setTerminalId(request.getTerminalId());
        session.setState("CARD_READ");
        session.setPinAttempts(0);
        session.setCreatedAt(LocalDateTime.now());
        session.setExpiresAt(LocalDateTime.now().plusMinutes(5)); // 5 minute timeout
        
        sessionRepository.save(session);
        
        // Publish domain event
        eventPublisher.publishCardInserted(request.getAccountId(), request.getTerminalId());
        
        CardInsertResponse response = new CardInsertResponse();
        response.setSessionId(session.getSessionId());
        response.setAccountHolder(accountInfo.getHolderName());
        response.setAccountType(accountInfo.getAccountType());
        
        return response;
    }
    
    /**
     * Verify PIN entry
     * Equivalent to TAL PROC PROCESS_PIN_ENTRY and VERIFY_PIN
     */
    public AuthenticationResponse verifyPin(PinVerifyRequest request) {
        // Retrieve session
        Session session = sessionRepository.findBySessionId(request.getSessionId())
            .orElseThrow(() -> new SessionNotFoundException("Session not found"));
        
        // Check session state and expiry
        if (!"CARD_READ".equals(session.getState()) && !"PIN_ENTRY".equals(session.getState())) {
            throw new InvalidSessionStateException("Invalid session state for PIN entry");
        }
        
        if (session.getExpiresAt().isBefore(LocalDateTime.now())) {
            throw new SessionExpiredException("Session has expired");
        }
        
        // Verify PIN with HSM
        boolean pinValid = hsmClient.verifyPin(session.getAccountId(), request.getEncryptedPin());
        
        if (pinValid) {
            // PIN verification successful
            session.setState("AUTHED");
            session.setPinAttempts(0);
            session.setExpiresAt(LocalDateTime.now().plusMinutes(10)); // Extend session
            sessionRepository.save(session);
            
            // Publish success event
            eventPublisher.publishPinVerified(session.getAccountId(), session.getTerminalId());
            eventPublisher.publishSessionStarted(session.getSessionId(), session.getAccountId());
            
            AuthenticationResponse response = new AuthenticationResponse();
            response.setSessionId(session.getSessionId());
            response.setAccountId(session.getAccountId());
            response.setExpiresAt(session.getExpiresAt());
            response.setRemainingPinAttempts(MAX_PIN_ATTEMPTS);
            
            return response;
            
        } else {
            // PIN verification failed
            session.setPinAttempts(session.getPinAttempts() + 1);
            session.setState("PIN_ENTRY");
            
            // Publish failure event
            eventPublisher.publishPinFailed(session.getAccountId(), session.getPinAttempts());
            
            if (session.getPinAttempts() >= MAX_PIN_ATTEMPTS) {
                // Lock account after max attempts
                accountServiceClient.lockAccount(session.getAccountId());
                session.setState("LOCKED");
                
                // Publish lockout event
                eventPublisher.publishAccountLocked(session.getAccountId(), session.getTerminalId());
                
                sessionRepository.save(session);
                throw new AccountLockedException("Account locked after " + MAX_PIN_ATTEMPTS + " failed attempts");
            }
            
            sessionRepository.save(session);
            
            AuthenticationResponse response = new AuthenticationResponse();
            response.setRemainingPinAttempts(MAX_PIN_ATTEMPTS - session.getPinAttempts());
            
            throw new InvalidPinException("Invalid PIN. " + response.getRemainingPinAttempts() + " attempts remaining");
        }
    }
    
    /**
     * End session
     * Equivalent to TAL PROC END_SESSION
     */
    public void endSession(String sessionId) {
        Session session = sessionRepository.findBySessionId(sessionId)
            .orElseThrow(() -> new SessionNotFoundException("Session not found"));
        
        session.setState("SESSION_END");
        session.setExpiresAt(LocalDateTime.now());
        sessionRepository.save(session);
        
        // Publish session end event
        eventPublisher.publishSessionEnded(sessionId, session.getAccountId());
    }
    
    /**
     * Validate session for other services
     */
    public Session validateSession(String sessionId) {
        Session session = sessionRepository.findBySessionId(sessionId)
            .orElseThrow(() -> new SessionNotFoundException("Session not found"));
        
        if (session.getExpiresAt().isBefore(LocalDateTime.now())) {
            throw new SessionExpiredException("Session has expired");
        }
        
        if (!"AUTHED".equals(session.getState())) {
            throw new InvalidSessionStateException("Session not authenticated");
        }
        
        return session;
    }
}