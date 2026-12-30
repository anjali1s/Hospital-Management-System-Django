
document.addEventListener("DOMContentLoaded", () => {

    // Scroll reveal animation
    const sections = document.querySelectorAll(
        ".services-page .service-intro, " +
        ".services-page .department-card, " +
        ".services-page .other-service-card, " +
        ".services-page .journey-step, " +
        ".services-page .faq-item"
    );

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    if (reducedMotion || !("IntersectionObserver" in window)) {

        sections.forEach(section => {
            section.classList.add("visible");
        });

    } else {

        const observer = new IntersectionObserver(entries => {

            entries.forEach(entry => {

                if (entry.isIntersecting) {
                    entry.target.classList.add("visible");
                    observer.unobserve(entry.target);
                }

            });

        }, {
            threshold: 0.12
        });

        sections.forEach(section => {
            observer.observe(section);
        });

    }


    // FAQ accordion - one question at a time
    const faqItems = document.querySelectorAll(
        ".services-page .faq-item"
    );

    faqItems.forEach(item => {

        item.addEventListener("toggle", () => {

            if (item.open) {

                faqItems.forEach(otherItem => {

                    if (otherItem !== item) {
                        otherItem.open = false;
                    }

                });

            }

        });

    });


    // Smooth scrolling for internal links
    document.querySelectorAll(
        '.services-page a[href^="#"]'
    ).forEach(link => {

        link.addEventListener("click", event => {

            const target = document.querySelector(
                link.getAttribute("href")
            );

            if (target) {
                event.preventDefault();

                target.scrollIntoView({
                    behavior: reducedMotion ? "auto" : "smooth",
                    block: "start"
                });
            }

        });

    });

});
