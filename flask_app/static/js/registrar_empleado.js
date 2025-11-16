// Archivo: static/js/register_empleado.js

document.addEventListener("DOMContentLoaded", () => {
    const API_URL = "http://127.0.0.1:5000";

    /* ==================== REGISTRAR EMPLEADO ==================== */
    const formRegister = document.getElementById("formEmpleadoRegister");
    const mensaje = document.getElementById("registrar");

    if (formRegister) {
        formRegister.addEventListener("submit", async (e) => {
            e.preventDefault();

            const datos = {
                nombre: document.querySelector("[name='nombre']").value,
                fecha_nacimiento: document.querySelector("[name='fecha_nacimiento']").value,
                curp: document.querySelector("[name='curp']").value,
                estado_civil: document.querySelector("[name='estado_civil']").value,
                telefono: document.querySelector("[name='telefono']").value,
                correo: document.querySelector("[name='correo']").value,
                estudios: document.querySelector("[name='estudios']").value,
                cargo: document.querySelector("[name='cargo']").value,
                contrasena: document.querySelector("[name='contrasena']").value,
                numero: document.querySelector("[name='numero']").value,
                calle: document.querySelector("[name='calle']").value,
                colonia: document.querySelector("[name='colonia']").value,
                municipio: document.querySelector("[name='municipio']").value,
                estado: document.querySelector("[name='estado']").value,
                es_admin: document.getElementById("es_admin").checked ? 1 : 0
            };

            mensaje.textContent = "Registrando empleado...";
            mensaje.style.color = "gray";

            try {
                const respuesta = await fetch(`${API_URL}/registrar_empleado`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(datos)
                });

                const resultado = await respuesta.json();

                if (respuesta.ok && resultado.exito) {
                    mensaje.textContent = `✅ Empleado ${datos.nombre} registrado con éxito. ID: ${resultado.id_empleado}`;
                    mensaje.style.color = "green";
                    formRegister.reset();
                } else {
                    mensaje.textContent = resultado.mensaje || "Error al registrar el empleado.";
                    mensaje.style.color = "red";
                }
            } catch (error) {
                console.error("Error al registrar empleado:", error);
                mensaje.textContent = "❌ Error al conectar o procesar la solicitud.";
                mensaje.style.color = "red";
            }
        });
    }

    /* ==================== EDITAR EMPLEADO ==================== */
    const formEditar = document.getElementById("formEmpleadoEditar");
    if (formEditar) {
        formEditar.addEventListener("submit", async (e) => {
            e.preventDefault();

            const datosEditar = {
                id_empleado: document.querySelector("#formEmpleadoEditar [name='id_empleado']").value,
                telefono: document.querySelector("#formEmpleadoEditar [name='telefono']").value,
                correo: document.querySelector("#formEmpleadoEditar [name='correo']").value,
                cargo: document.querySelector("#formEmpleadoEditar [name='cargo']").value
            };

            try {
                const respuesta = await fetch(`${API_URL}/editar_empleado`, {
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(datosEditar)
                });

                const resultado = await respuesta.json();

                if (respuesta.ok && resultado.exito) {
                    alert(`✅ Empleado actualizado correctamente.`);
                    formEditar.reset();
                } else {
                    alert(resultado.mensaje || "Error al actualizar el empleado.");
                }
            } catch (error) {
                console.error("Error al editar empleado:", error);
                alert("❌ Error al conectar o procesar la solicitud.");
            }
        });
    }

    /* ==================== ELIMINAR EMPLEADO ==================== */
    const formEliminar = document.getElementById("formEmpleadoEliminar");
    if (formEliminar) {
        formEliminar.addEventListener("submit", async (e) => {
            e.preventDefault();

            const idEmpleado = document.querySelector("#formEmpleadoEliminar [name='id_empleado']").value;

            if (!confirm(`¿Seguro que deseas eliminar al empleado con ID ${idEmpleado}?`)) return;

            try {
                const respuesta = await fetch(`${API_URL}/eliminar_empleado/${idEmpleado}`, {
                    method: "DELETE"
                });

                const resultado = await respuesta.json();

                if (respuesta.ok && resultado.exito) {
                    alert("🗑️ Empleado eliminado correctamente.");
                    formEliminar.reset();
                } else {
                    alert(resultado.mensaje || "Error al eliminar el empleado.");
                }
            } catch (error) {
                console.error("Error al eliminar empleado:", error);
                alert("❌ Error al conectar o procesar la solicitud.");
            }
        });
    }
});
