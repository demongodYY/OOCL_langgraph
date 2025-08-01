// Coding Rule: Naming Conventions (Interface: UpperCamelCase)
// Layer: Data Access Layer
// Job: Responsible for all communication with the database for the User entity.
//      Abstracts the data storage details from the Business Logic Layer.
package com.projectx.user.repository;

import com.projectx.user.model.User;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.Optional;

@Repository
public interface UserRepository extends JpaRepository<User, Long> {

    // Spring Data JPA automatically implements this method based on its name.
    // This is a custom query method to find a user by their email address.
    Optional<User> findByEmail(String email);
}