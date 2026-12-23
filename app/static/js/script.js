
document.addEventListener("DOMContentLoaded", function () {
    const loginForm = document.getElementById("loginForm");

    if (!loginForm) return;

    loginForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const message = document.getElementById("loginMessage");
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        message.textContent = "Signing in...";
        message.style.color = "#2563b9";

        try {
            const response = await fetch("/api/auth/login", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, password })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Login failed");
            }

            localStorage.setItem("access_token", result.access_token);

            const userResponse = await fetch("/api/auth/me", {
                headers: {
                    "Authorization": "Bearer " + result.access_token
                }
            });

            if (!userResponse.ok) {
                throw new Error("Could not verify account role.");
            }

            const user = await userResponse.json();

            message.textContent = "Login successful!";
            message.style.color = "green";

            if (user.role === "Administrator") {
                location.href = "/dashboard/admin";
            } else if (user.role === "Support Agent") {
                location.href = "/dashboard/agent";
            } else if (user.role === "Employee") {
                location.href = "/dashboard/employee";
            } else {
                throw new Error("Unknown account role.");
            }

        } catch (error) {
            localStorage.removeItem("access_token");
            message.textContent = error.message;
            message.style.color = "red";
        }
    });

    document.querySelectorAll(".demo-account").forEach(button => {
        button.addEventListener("click", function () {
            document.getElementById("email").value = this.dataset.email;
            document.getElementById("password").value = this.dataset.password;
            document.getElementById("loginMessage").textContent = "";
        });
    });
});