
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