// Coding Rule: DTOs & Immutability
// This record is an immutable DTO for incoming request data.
package com.projectx.user.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotEmpty;

public record CreateUserRequestDto(
    @NotEmpty(message = "First name cannot be empty.")
    String firstName,

    @NotEmpty(message = "Last name cannot be empty.")
    String lastName,

    @NotEmpty(message = "Email cannot be empty.")
    @Email(message = "Email should be valid.")
    String email
) {}