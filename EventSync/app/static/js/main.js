
document.addEventListener("DOMContentLoaded", function () {

    // Automatically hide notification messages after 5 seconds
    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(function (alert) {
        setTimeout(function () {
            alert.style.transition = "opacity 0.5s ease";
            alert.style.opacity = "0";

            setTimeout(function () {
                alert.remove();
            }, 500);

        }, 5000);
    });

    // Prevent accidental empty form submissions
    const forms = document.querySelectorAll("form");

    forms.forEach(function (form) {
        form.addEventListener("submit", function (event) {

            const requiredFields = form.querySelectorAll("[required]");

            for (const field of requiredFields) {
                if (!field.value.trim()) {
                    event.preventDefault();
                    alert("Please fill in all required fields.");
                    field.focus();
                    return;
                }
            }

        });
    });

});
