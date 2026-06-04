package com.atm.auth;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.openfeign.EnableFeignClients;
import org.springframework.kafka.annotation.EnableKafka;

/**
 * Authentication Service Application
 * 
 * Microservice responsible for:
 * - Card validation and insertion processing
 * - PIN verification with HSM integration  
 * - Session management and lifecycle
 * - Account lockout management
 * 
 * Replaces TAL modules: CARDPIN.TAL, SESSION.TAL (auth portions)
 */
@SpringBootApplication
@EnableFeignClients
@EnableKafka
public class AuthenticationServiceApplication {
    
    public static void main(String[] args) {
        SpringApplication.run(AuthenticationServiceApplication.class, args);
    }
}