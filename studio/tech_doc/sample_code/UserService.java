// Coding Rule: Naming Conventions (Class: UpperCamelCase, Method: lowerCamelCase)
// Layer: Business Logic Layer
// Job: Contains the business logic, rules, and orchestrates operations.
//      It is decoupled from the HTTP protocol.
package com.projectx.user.service;

import com.projectx.user.dto.CreateUserRequestDto;
import com.projectx.user.dto.UserDto;
import com.projectx.user.exception.UserNotFoundException;
import com.projectx.user.model.User;
import com.projectx.user.repository.UserRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class UserService {

    // Coding Rule: Single Responsibility Principle
    // This service is solely responsible for user-related business operations.
    private final UserRepository userRepository;
    
    // Coding Rule: Logging
    // Use SLF4J for logging. Get logger instance for the class.
    private static final Logger log = LoggerFactory.getLogger(UserService.class);


    // Use constructor injection for dependencies - it's a best practice.
    public UserService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    /**
     * Creates a new user based on the provided data.
     * @param requestDto DTO containing new user details.
     * @return The created user's data.
     */
    @Transactional // Ensures the entire method runs within a single database transaction.
    public UserDto createUser(CreateUserRequestDto requestDto) {
        // Business Rule: Check if a user with the same email already exists.
        userRepository.findByEmail(requestDto.email()).ifPresent(user -> {
            throw new IllegalStateException("User with email " + requestDto.email() + " already exists.");
        });

        User user = new User();
        user.setFirstName(requestDto.firstName());
        user.setLastName(requestDto.lastName());
        user.setEmail(requestDto.email());

        User savedUser = userRepository.save(user);

        // Coding Rule: Logging
        // Log meaningful business events at INFO level.
        log.info("New user created with ID: {}", savedUser.getId());

        return toUserDto(savedUser);
    }

    /**
     * Retrieves a user by their ID.
     * @param id The ID of the user to retrieve.
     * @return The user's data.
     * @throws UserNotFoundException if no user with the given ID is found.
     */
    @Transactional(readOnly = true) // A read-only transaction is more efficient.
    public UserDto getUserById(Long id) {
        // Coding Rule: Exception Handling
        // Throw custom, specific exceptions for business errors.
        User user = userRepository.findById(id)
                .orElseThrow(() -> new UserNotFoundException("User not found with id: " + id));
        
        log.debug("Fetched user with ID: {}", id); // Use DEBUG for development details
        
        return toUserDto(user);
    }

    // Coding Rule: DTOs
    // Use a private helper method to map the internal User entity to a public UserDto.
    // This prevents exposing the internal domain model.
    private UserDto toUserDto(User user) {
        return new UserDto(user.getId(), user.getFirstName(), user.getLastName(), user.getEmail());
    }
}