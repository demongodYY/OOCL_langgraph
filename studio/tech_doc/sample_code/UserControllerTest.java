// 测试代码遵循与主代码相同的包结构
package com.projectx.user.controller;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.projectx.user.dto.CreateUserRequestDto;
import com.projectx.user.dto.UserDto;
import com.projectx.user.exception.UserNotFoundException;
import com.projectx.user.service.UserService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

/**
 * Coding Rule: Testing
 * - 为 Controller 编写集成测试，以确保 API 端点按预期工作。
 * - @WebMvcTest 注解用于专门测试 Web 层（Controller），而不需要启动整个应用程序。
 * - 使用 @MockBean 来模拟 Controller 的依赖（例如 UserService），从而隔离测试范围。
 */
@WebMvcTest(UserController.class)
class UserControllerTest {

    // MockMvc 允许我们模拟 HTTP 请求并验证响应，而无需启动完整的 Web 服务器。
    @Autowired
    private MockMvc mockMvc;

    // @MockBean 创建一个 UserService 的 Mock 对象，并将其注入到 Spring 应用上下文中。
    // 这将替换真实的 Service 实现，使我们能够控制其行为。
    @MockBean
    private UserService userService;

    // ObjectMapper 用于将 Java 对象序列化为 JSON 字符串，反之亦然。
    @Autowired
    private ObjectMapper objectMapper;

    @Test
    void getUserById_whenUserExists_shouldReturnUserAndOkStatus() throws Exception {
        // Arrange (准备)
        // 1. 创建一个预期的 DTO 对象。
        UserDto userDto = new UserDto(1L, "John", "Doe", "john.doe@example.com");
        
        // 2. 配置 Mockito：当调用 userService.getUserById(1L) 时，返回上面创建的 DTO。
        when(userService.getUserById(1L)).thenReturn(userDto);

        // Act & Assert (执行与断言)
        // 3. 使用 MockMvc 模拟一个 GET 请求到 "/api/v1/users/1"。
        mockMvc.perform(get("/api/v1/users/{id}", 1L))
                // 4. 验证 HTTP 响应状态码是否为 200 OK。
                .andExpect(status().isOk())
                // 5. 验证响应体的内容类型是否为 JSON。
                .andExpect(content().contentType(MediaType.APPLICATION_JSON))
                // 6. 使用 JsonPath 验证响应体 JSON 中的字段值是否正确。
                .andExpect(jsonPath("$.id").value(1L))
                .andExpect(jsonPath("$.firstName").value("John"))
                .andExpect(jsonPath("$.email").value("john.doe@example.com"));
    }

    @Test
    void getUserById_whenUserNotFound_shouldReturnNotFoundStatus() throws Exception {
        // Arrange
        // 配置 Mockito：当调用 userService.getUserById 时，抛出 UserNotFoundException。
        // 我们需要一个 GlobalExceptionHandler 来处理这个异常并返回 404。
        when(userService.getUserById(anyLong())).thenThrow(new UserNotFoundException("User not found"));

        // Act & Assert
        mockMvc.perform(get("/api/v1/users/{id}", 99L))
                // 验证 HTTP 响应状态码是否为 404 Not Found。
                .andExpect(status().isNotFound());
    }

    @Test
    void createUser_whenRequestIsValid_shouldReturnCreatedUserAndCreatedStatus() throws Exception {
        // Arrange
        // 1. 创建请求体 DTO 和预期的响应 DTO。
        var requestDto = new CreateUserRequestDto("Jane", "Doe", "jane.doe@example.com");
        var responseDto = new UserDto(2L, "Jane", "Doe", "jane.doe@example.com");

        // 2. 配置 Mockito：当调用 createUser 时，返回预期的响应 DTO。
        when(userService.createUser(any(CreateUserRequestDto.class))).thenReturn(responseDto);

        // Act & Assert
        mockMvc.perform(post("/api/v1/users")
                        .contentType(MediaType.APPLICATION_JSON)
                        // 将请求 DTO 序列化为 JSON 字符串作为请求体。
                        .content(objectMapper.writeValueAsString(requestDto)))
                // 验证 HTTP 响应状态码是否为 201 Created。
                .andExpect(status().isCreated())
                // 验证返回的 JSON 是否与预期的响应 DTO 匹配。
                .andExpect(jsonPath("$.id").value(2L))
                .andExpect(jsonPath("$.firstName").value("Jane"));
    }
    
    @Test
    void createUser_whenRequestIsInvalid_shouldReturnBadRequestStatus() throws Exception {
        // Arrange
        // 创建一个无效的请求体（firstName 为空）。
        var invalidRequestDto = new CreateUserRequestDto("", "Doe", "bad.email@example.com");
        
        // Act & Assert
        mockMvc.perform(post("/api/v1/users")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(invalidRequestDto)))
                // @Valid 注解会触发验证，因此我们期望得到 400 Bad Request 状态。
                .andExpect(status().isBadRequest());
    }
}