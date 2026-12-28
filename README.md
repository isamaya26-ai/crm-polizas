# CRM de Pólizas y Alertas de Vencimiento

Proyecto formativo desarrollado como evidencia de aprendizaje para la tecnología en **Análisis y Desarrollo de Software (ADSO)** del **SENA**.

## Descripción
Esta es una aplicación web sencilla que desarrollé para gestionar clientes y hacer seguimiento a sus pólizas de seguros. El objetivo principal es evitar que se pasen las fechas de renovación, mostrando alertas automáticas según el estado de cada póliza.

## Funcionalidades actuales
Hasta el momento, el sistema permite:
- **Gestión de clientes:** Registrar y listar clientes en la base de datos.
- **Registro de pólizas:** Asociar cada póliza a un cliente existente (con número de póliza, aseguradora, ramo, valor, fecha de inicio y fecha de vencimiento).
- **Alertas automáticas de vencimiento:** Al cargar la página, el sistema calcula los días restantes y clasifica cada póliza en:
  - 🔴 **Vencida:** La fecha ya pasó.
  - 🟡 **Próxima a vencer:** Faltan 30 días o menos.
  - 🟢 **Vigente:** Faltan más de 30 días.
- **Editar pólizas:** Corregir o actualizar cualquier dato de una póliza ya registrada.
- **Renovar (+1 año):** Botón rápido que actualiza automáticamente la fecha de inicio y vencimiento sumando un año.
- **Exportar a Excel (CSV):** Descarga el listado de pólizas con su estado y días restantes en un archivo `.csv` listo para abrir en Excel.
- **Eliminar registros:** Borrar pólizas de prueba o que ya no se necesiten.

## Tecnologías utilizadas
- **Python 3**
- **Flask** (framework web)
- **SQLite** (base de datos local)
- **HTML y CSS** (interfaz web y plantillas Jinja2)

## Estructura del proyecto
```text
crm_polizas/
├── app.py                  # Lógica del servidor, rutas y conexión a SQLite
├── templates/
│   ├── clientes.html       # Vista de registro y listado de clientes
│   ├── polizas.html        # Vista principal de pólizas y tablero de alertas
│   └── editar_poliza.html  # Formulario para editar una póliza existente
├── .gitignore              # Archivos excluidos del repositorio (como la BD local)
└── README.md               # Documentación del proyecto
