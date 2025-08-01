// Coding Rule: Naming Conventions
// - Package: com.company.project.feature (com.projectx.user)
// - Class: UpperCamelCase (User)
// - Database Table/Columns: snake_case (users, first_name)
package com.projectx.user.model;

import jakarta.persistence.*;

@Entity
@Table(name = "users") // Explicitly naming the table using snake_case
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    // Naming Convention: lowerCamelCase for variables (firstName)
    // The physical naming strategy in application.yml will map this to 'first_name' in the DB.
    @Column(nullable = false)
    private String firstName;

    @Column(nullable = false)
    private String lastName;

    @Column(nullable = false, unique = true)
    private String email;

    // Standard getters and setters
    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    public String getFirstName() { return firstName; }
    public void setFirstName(String firstName) { this.firstName = firstName; }
    public String getLastName() { return lastName; }
    public void setLastName(String lastName) { this.lastName = lastName; }
    public String getEmail() { return email; }
    public void setEmail(String email) { this.email = email; }
}