package com.atm.auth.client;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;

/**
 * HSM Client
 * 
 * Integrates with Hardware Security Module for PIN verification.
 * Replaces the direct PIN comparison from TAL VERIFY_PIN procedure
 * with secure HSM-based verification.
 */
@Component
public class HsmClient {
    
    @Value("${hsm.endpoint}")
    private String hsmEndpoint;
    
    @Value("${hsm.timeout:5000}")
    private int hsmTimeout;
    
    private final RestTemplate restTemplate;
    
    public HsmClient() {
        this.restTemplate = new RestTemplate();
        // Configure timeout and other settings
    }
    
    /**
     * Verify PIN using HSM
     * 
     * In production, this would:
     * 1. Send the encrypted PIN block to the HSM
     * 2. HSM decrypts and verifies against stored PIN
     * 3. Returns verification result without exposing plaintext PIN
     * 
     * This maintains the security model from the original TAL system
     * where PIN verification happens in secure hardware.
     */
    public boolean verifyPin(String accountId, String encryptedPinBlock) {
        try {
            HsmVerifyRequest request = new HsmVerifyRequest();
            request.setAccountId(accountId);
            request.setEncryptedPinBlock(encryptedPinBlock);
            request.setPinFormat("ISO-0"); // ISO-0 PIN block format
            
            HsmVerifyResponse response = restTemplate.postForObject(
                hsmEndpoint + "/verify-pin", 
                request, 
                HsmVerifyResponse.class
            );
            
            return response != null && response.isVerified();
            
        } catch (Exception e) {
            // Log HSM communication error
            // In production, this might trigger fallback procedures
            // or security alerts
            throw new HsmCommunicationException("HSM verification failed", e);
        }
    }
    
    /**
     * HSM Request DTO
     */
    public static class HsmVerifyRequest {
        private String accountId;
        private String encryptedPinBlock;
        private String pinFormat;
        
        // Getters and setters
        public String getAccountId() { return accountId; }
        public void setAccountId(String accountId) { this.accountId = accountId; }
        
        public String getEncryptedPinBlock() { return encryptedPinBlock; }
        public void setEncryptedPinBlock(String encryptedPinBlock) { this.encryptedPinBlock = encryptedPinBlock; }
        
        public String getPinFormat() { return pinFormat; }
        public void setPinFormat(String pinFormat) { this.pinFormat = pinFormat; }
    }
    
    /**
     * HSM Response DTO
     */
    public static class HsmVerifyResponse {
        private boolean verified;
        private String errorCode;
        private String errorMessage;
        
        // Getters and setters
        public boolean isVerified() { return verified; }
        public void setVerified(boolean verified) { this.verified = verified; }
        
        public String getErrorCode() { return errorCode; }
        public void setErrorCode(String errorCode) { this.errorCode = errorCode; }
        
        public String getErrorMessage() { return errorMessage; }
        public void setErrorMessage(String errorMessage) { this.errorMessage = errorMessage; }
    }
    
    /**
     * HSM Communication Exception
     */
    public static class HsmCommunicationException extends RuntimeException {
        public HsmCommunicationException(String message, Throwable cause) {
            super(message, cause);
        }
    }
}