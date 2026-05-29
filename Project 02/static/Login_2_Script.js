document.addEventListener("DOMContentLoaded", function () {
    setTimeout(() => {
        const toast = document.querySelector('.toast');
        let btn = document.getElementById("submitBtn");

        if (toast) {
            toast.style.opacity = "0";
            toast.style.transition = "opacity 0.5s ease";
            setTimeout(() => {
                toast.style.display = "none";
            }, 500);
        }
    }, 3000);
});
