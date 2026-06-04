package com.atm.auth.entity;

import javax.persistence.*;
import java.time.LocalDateTime;

/**
 * Session Entity
 * 
 * Represents an ATM session in the database.
 * Maps to the session_rec STRUCT from SESSION.TAL
 */
@Entity
@Table(name = "sessions")
public class Session {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(name = "session_id", unique = true, nullable = false)
    private String sessionId;
    
    @Column(name = "account_id", nullable = false, length = 8)
    private String accountId;
    
    @Column(name = "terminal_id", nullable = false)
    private Integer terminalId;
    
    @Column(name = "state", nullable = false)
    private String state; // IDLE, CARD_READ, PIN_ENTRY, AUTHED, etc.
    
    @Column(name = "pin_attempts", nullable = false)
    private Integer pinAttempts = 0;
    
    @Column(name = "created_at", nullable = false)
    private LocalDateTime createdAt;
    
    @Column(name = "expires_at", nullable = false)
    private LocalDateTime expiresAt;
    
    @Column(name = "pending_amount")
    private Double pendingAmount;
    
    @Column(name = "transfer_destination", length = 8)
    private String transferDestination;
    
    // Constructors
    public Session() {}
    
    public Session(String sessionId, String accountId, Integer terminalId) {
        this.sessionId = sessionId;
        this.accountId = accountId;
        this.terminalId = terminalId;
        this.state = "IDLE";
        this.pinAttempts = 0;
        this.createdAt = LocalDateTime.now();
    }
    
    // Getters and Setters
    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    
    public String getSessionId() { return sessionId; }
    public void setSessionId(String sessionId) { this.sessionId = sessionId; }
    
    public String getAccountId() { return accountId; }
    public void setAccountId(String accountId) { this.accountId = accountId; }
    
    public Integer getTerminalId() { return terminalId; }
    public void setTerminalId(Integer terminalId) { this.terminalId = terminalId; }
    
    public String getState() { return state; }
    public void setState(String state) { this.state = state; }
    
    public Integer getPinAttempts() { return pinAttempts; }
    public void setPinAttempts(Integer pinAttempts) { this.pinAttempts = pinAttempts; }
    
    public LocalDateTime getCreatedAt() { return createdAt; }
    public void setCreatedAt(LocalDateTime createdAt) { this.createdAt = createdAt; }
    
    public LocalDateTime getExpiresAt() { return expiresAt; }
    public void setExpiresAt(LocalDateTime expiresAt) { this.expiresAt = expiresAt; }
    
    public Double getPendingAmount() { return pendingAmount; }
    public void setPendingAmount(Double pendingAmount) { this.pendingAmount = pendingAmount; }
    
    public String getTransferDestination() { return transferDestination; }
    public void setTransferDestination(String transferDestination) { this.transferDestination = transferDestination; }
}