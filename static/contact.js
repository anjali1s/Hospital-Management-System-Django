document.addEventListener("DOMContentLoaded", () => {

    const form = document.querySelector("#contactForm");

    if (!form) return;

    const fields = form.querySelectorAll(
        "input:not([type='hidden']), textarea"
    );

    // Show validation error
    function showError(field, message) {

        field.classList.add("invalid");

        const error = field.parentElement.querySelector(".field-error");

        if (error) {
            error.textContent = message;
        }
    }

    // Clear validation error
    function clearError(field) {

        field.classList.remove("invalid");

        const error = field.parentElement.querySelector(".field-error");

        if (error) {
            error.textContent = "";
        }
    }

    // Validate individual fields
    function validate(field) {

        const value = field.value.trim();

        clearError(field);

        if (!value) {
            showError(field, "This field is required.");
            return false;
        }

        // Name validation
        if (field.name === "name") {

            if (!/^[a-zA-Z\s.'-]{2,100}$/.test(value)) {
                showError(field, "Enter a valid name.");
                return false;
            }
        }

        // Email validation
        if (field.name === "email") {

            if (
                value.length > 254 ||
                !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)
            ) {
                showError(field, "Enter a valid email address.");
                return false;
            }
        }

        // Phone validation
        if (field.name === "phone") {

            if (!/^\+?[0-9\s()-]{10,16}$/.test(value)) {
                showError(field, "Enter a valid phone number.");
                return false;
            }

            const digits = value.replace(/\D/g, "");

            if (digits.length < 10 || digits.length > 15) {
                showError(field, "Phone number must contain 10 to 15 digits.");
                return false;
            }
        }

        // Subject validation
        if (field.name === "subject") {

            if (value.length < 3 || value.length > 150) {
                showError(field, "Subject must contain 3 to 150 characters.");
                return false;
            }
        }

        // Message validation
        if (field.name === "message") {

            if (value.length < 10) {
                showError(field, "Message must contain at least 10 characters.");
                return false;
            }
        }

        return true;
    }

    // Validate on blur and clear errors while typing
    fields.forEach(field => {

        field.addEventListener("blur", () => {
            validate(field);
        });

        field.addEventListener("input", () => {

            if (field.classList.contains("invalid")) {
                validate(field);
            }

        });

    });

    // Form submission
    form.addEventListener("submit", event => {

        let valid = true;
        let firstInvalid = null;

        fields.forEach(field => {

            if (!validate(field)) {

                valid = false;

                if (!firstInvalid) {
                    firstInvalid = field;
                }

            }

        });

        if (!valid) {

            event.preventDefault();

            firstInvalid.focus();

            return;
        }

    });

});