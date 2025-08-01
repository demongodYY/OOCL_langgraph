// Coding Rule: Naming Conventions (Class: UpperCamelCase)
// Layer: Presentation Layer
// Job: Handles HTTP requests, validates incoming data (DTOs), and delegates
//      the request to the service layer.
package com.projectx.user.controller;

import com.projectx.user.dto.CreateUserRequestDto;
import com.projectx.user.dto.UserDto;
import com.projectx.user.service.UserService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/users") // Versioning the API in the URL is a common practice.
public class UserController {

    // This layer depends on the Business Logic Layer (Service).
    private final UserService userService;

    public UserController(UserService userService) {
        this.userService = userService;
    }

    /**
     * API endpoint to get a user by their ID.
     * GET /api/v1/users/{id}
     */
    @GetMapping("/{id}")
    public ResponseEntity<UserDto> getUserById(@PathVariable Long id) {
        UserDto userDto = userService.getUserById(id);
        return ResponseEntity.ok(userDto);
    }

    /**
     * API endpoint to create a new user.
     * POST /api/v1/users
     */
    @PostMapping
    public ResponseEntity<UserDto> createUser(@Valid @RequestBody CreateUserRequestDto requestDto) {
        // Coding Rule: Security
        // Use @Valid to trigger validation on the DTO, sanitizing user input.
        UserDto createdUser = userService.createUser(requestDto);
        return new ResponseEntity<>(createdUser, HttpStatus.CREATED);
    }
}