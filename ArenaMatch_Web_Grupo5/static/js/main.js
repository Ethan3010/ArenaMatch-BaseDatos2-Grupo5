document.addEventListener("DOMContentLoaded", () => {
    const botonesEliminar = document.querySelectorAll(".form-eliminar");
    botonesEliminar.forEach(form => {
        form.addEventListener("submit", (e) => {
            if (!confirm("¿Seguro que deseas eliminar este equipo de SQL Server?")) {
                e.preventDefault();
            }
        });
    });
});