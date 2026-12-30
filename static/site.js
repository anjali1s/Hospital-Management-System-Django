
document.addEventListener("DOMContentLoaded", () => {

    const sections = document.querySelectorAll(
        ".top, .quick, .about, #departments, #doctors, #facilities, .service-grid, .process, .cta"
    );

    const observer = new IntersectionObserver((entries) => {

        entries.forEach(entry => {

            if (entry.isIntersecting) {
                entry.target.classList.add("visible");
                observer.unobserve(entry.target);
            }

        });

    }, {
        threshold: 0.1
    });

    sections.forEach(section => {
        section.classList.add("reveal");
        observer.observe(section);
    });

});

// Department click → Doctor search
document.querySelectorAll("[data-find]").forEach(item => {

    item.addEventListener("click", () => {

        const searchInput = document.querySelector("#finder");

        if (searchInput) {
            searchInput.value = item.dataset.find;
        }

    });

});