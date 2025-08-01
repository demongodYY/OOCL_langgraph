// Testing style is similar to a controller test, using Spring's context.
package com.projectx.user.service;

import com.projectx.user.dto.CreateUserRequestDto;
import com.projectx.user.exception.UserNotFoundException;
import com.projectx.user.model.User;
import com.projectx.user.repository.UserRepository;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.mock.mockito.MockBean;

import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;


/**
 * Coding Rule: Testing
 * - This test is written in an integration test style for the service layer.
 * - @SpringBootTest loads the Spring application context, allowing for dependency injection.
 * - @Autowired is used to inject the bean under test (UserService).
 * - @MockBean creates a Mockito mock for the repository and registers it in the Spring context,
 * replacing the real implementation. This isolates the service from the actual database.
 */
@SpringBootTest
class UserServiceTest {

    @Autowired
    private UserService userService;

    @MockBean
    private UserRepository userRepository;

    @Test
    void getUserById_whenUserExists_shouldReturnUserDto() {
        // Arrange
        User user = new User();
        user.setId(1L);
        user.setFirstName("John");
        user.setLastName("Doe");
        user.setEmail("john.doe@example.com");

        // Configure the mock repository's behavior
        when(userRepository.findById(1L)).thenReturn(Optional.of(user));

        // Act
        var result = userService.getUserById(1L);

        // Assert
        assertNotNull(result);
        assertEquals(1L, result.id());
        assertEquals("John", result.firstName());
    }

    @Test
    void getUserById_whenUserDoesNotExist_shouldThrowUserNotFoundException() {
        // Arrange
        // Configure the mock repository to return an empty result
        when(userRepository.findById(1L)).thenReturn(Optional.empty());

        // Act & Assert
        // Verify that the correct exception is thrown when the user is not found
        assertThrows(UserNotFoundException.class, () -> {
            userService.getUserById(1L);
        });
    }

    @Test
    void createUser_whenEmailIsUnique_shouldCreateAndReturnUser() {
        // Arrange
        var requestDto = new CreateUserRequestDto("Jane", "Doe", "jane.doe@example.com");

        User savedUser = new User();
        savedUser.setId(2L);
        savedUser.setFirstName("Jane");
        savedUser.setLastName("Doe");
        savedUser.setEmail("jane.doe@example.com");

        // Configure mock behavior for both checking email and saving the user
        when(userRepository.findByEmail(requestDto.email())).thenReturn(Optional.empty());
        when(userRepository.save(any(User.class))).thenReturn(savedUser);

        // Act
        var result = userService.createUser(requestDto);

        // Assert
        assertNotNull(result);
        assertEquals(2L, result.id());
        assertEquals("jane.doe@example.com", result.email());
    }
}