// Coding Rule: DTOs & Immutability
// Use DTOs to transfer data between layers.
// Java 17 records are excellent for creating simple, immutable DTOs.
package com.projectx.user.dto;

public record UserDto(
    Long id,
    String firstName,
    String lastName,
    String email
) {}