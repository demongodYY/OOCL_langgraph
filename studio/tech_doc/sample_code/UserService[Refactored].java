// Layer: Business Logic Layer
// Job: Contains the business logic and orchestrates operations.
//      Refactored to delegate mapping tasks to UserMapper.
package com.projectx.user.service;

import com.projectx.user.dto.CreateUserRequestDto;
import com.projectx.user.dto.UserDto;
import com.projectx.user.exception.UserNotFoundException;
import com.projectx.user.mapper.UserMapper;
import com.projectx.user.model.User;
import com.projectx.user.repository.UserRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class UserService {

    private static final Logger log = LoggerFactory.getLogger(UserService.class);
    private final UserRepository userRepository;
    private final UserMapper userMapper; // New dependency for mapping

    // Dependencies are injected via the constructor for best practice.
    public UserService(UserRepository userRepository, UserMapper userMapper) {
        this.userRepository = userRepository;
        this.userMapper = userMapper;
    }

    /**
     * Creates a new user after validating the request.
     * @param requestDto DTO containing new user details.
     * @return The created user's data.
     */
    @Transactional
    public UserDto createUser(CreateUserRequestDto requestDto) {
        // Business Rule: Check for email uniqueness.
        userRepository.findByEmail(requestDto.email()).ifPresent(u -> {
            throw new IllegalStateException("User with email " + requestDto.email() + " already exists.");
        });

        // Use the mapper to convert DTO to entity.
        User userToSave = userMapper.toEntity(requestDto);
        User savedUser = userRepository.save(userToSave);

        log.info("New user created with ID: {}", savedUser.getId());

        // Use the mapper to convert the saved entity back to a DTO for the response.
        return userMapper.toDto(savedUser);
    }

    /**
     * Retrieves a user by their ID.
     * @param id The ID of the user to retrieve.
     * @return The user's data.
     * @throws UserNotFoundException if the user is not found.
     */
    @Transactional(readOnly = true)
    public UserDto getUserById(Long id) {
        User user = userRepository.findById(id)
                .orElseThrow(() -> new UserNotFoundException("User not found with id: " + id));

        log.debug("Fetched user with ID: {}", id);

        // Delegate conversion to the mapper.
        return userMapper.toDto(user);
    }
}