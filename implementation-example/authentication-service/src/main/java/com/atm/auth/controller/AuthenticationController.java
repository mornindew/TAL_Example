package com.atm.auth.controller;

import com.atm.auth.dto.CardInsertRequest;
import com.atm.auth.dto.CardInsertResponse;
import com.atm.auth.dto.PinVerifyRequest;
import com.atm.auth.dto.AuthenticationResponse;
import com.atm.auth.service.AuthenticationService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import javax.validation.Valid;

/**
 * Authentication Controller
 * 
 * REST API endpoints for ATM authentication operations.
 * Implements the OpenAPI specification defined in the architecture.
 */
@RestController
@RequestMapping("/auth")
@Tag(name = "Authentication", description = "ATM Authentication API")
public class AuthenticationController {
    
    @Autowired
    private AuthenticationService authenticationService;
    
    /**
     * Process card insertion
     * Maps to TAL PROC PROCESS_CARD_INSERT
     */
    @PostMapping("/card-insert")
    @Operation(summary = "Process card insertion", 
               description = "Validates card and initiates session")
    @ApiResponse(responseCode = "200", description = "Card accepted")
    @ApiResponse(responseCode = "404", description = "Account not found")
    @ApiResponse(responseCode = "423", description = "Account locked")
    public ResponseEntity<CardInsertResponse> processCardInsert(
            @Valid @RequestBody CardInsertRequest request) {
        
        try {
            CardInsertResponse response = authenticationService.processCardInsert(request);
            return ResponseEntity.ok(response);
            
        } catch (AccountNotFoundException e) {
            return ResponseEntity.notFound().build();
            
        } catch (AccountLockedException e) {
            return ResponseEntity.status(HttpStatus.LOCKED).build();
        }
    }
    
    /**
     * Verify PIN entry
     * Maps to TAL PROC PROCESS_PIN_ENTRY and VERIFY_PIN
     */
    @PostMapping("/pin-verify")
    @Operation(summary = "Verify PIN", 
               description = "Verifies PIN against HSM and manages session state")
    @ApiResponse(responseCode = "200", description = "PIN verified successfully")
    @ApiResponse(responseCode = "401", description = "Invalid PIN")
    @ApiResponse(responseCode = "423", description = "Account locked after max attempts")
    public ResponseEntity<AuthenticationResponse> verifyPin(
            @Valid @RequestBody PinVerifyRequest request) {
        
        try {
            AuthenticationResponse response = authenticationService.verifyPin(request);
            return ResponseEntity.ok(response);
            
        } catch (InvalidPinException e) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED).build();
            
        } catch (AccountLockedException e) {
            return ResponseEntity.status(HttpStatus.LOCKED).build();
        }
    }
    
    /**
     * End session
     * Maps to TAL PROC END_SESSION
     */
    @PostMapping("/session-end")
    @Operation(summary = "End ATM session")
    public ResponseEntity<Void> endSession(@RequestParam String sessionId) {
        authenticationService.endSession(sessionId);
        return ResponseEntity.ok().build();
    }
}