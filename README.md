● Descripción general del sistema
● Herramientas utilizadas
● Pasos de configuración
● Consultas y métricas generadas
● Capturas de dashboards
● Conclusión: cómo la observabilidad mejora la operación y control de costos


Observabilidad en un Sistema de E-Commerce
📌 Descripción general del sistema

Este proyecto implementa una simulación completa de métricas de un sistema e-commerce (ventas, pagos, errores, infraestructura y experiencia de usuario), con métricas expuestas y enviadas a Prometheus Pushgateway.
La finalidad es facilitar la observabilidad proactiva, identificar cuellos de botella y monitorear indicadores clave de negocio (KPI) en Grafana.

🛠️ Herramientas utilizadas
Herramienta	Rol en el sistema
Python + prometheus_client	Simulación de métricas y envío al Pushgateway
Prometheus	Recolección de métricas (scraping desde Pushgateway)
Pushgateway	Recepción temporal de métricas de jobs batch/push
Grafana	Visualización avanzada con dashboards en tiempo real

⚙️ Pasos de configuración
1. Clonar el repositorio 

git clone https://github.com/yguerrat/examen-observabilidad.git

2. Instalar dependencias
pip install prometheus_client

3. Iniciar Prometheus y Pushgateway

# Inicia Pushgateway
docker run -d -p 9091:9091 prom/pushgateway

# Inicia Prometheus (con job pushgateway configurado)
docker run -d -p 9090:9090 \
  -v $(pwd)/prometheus.yml:/etc/prometheus/prometheus.yml \
  prom/prometheus

4. Ejecutar simulador de métricas

Simulación continua (cada 10 segundos):

python simulador_metrics.py --job ecommerce_job --instance ecommerce-sim-1 --pushgateway http://localhost:9091

📊 Consultas y métricas generadas

📈 Métricas nuevas destacadas:
Métrica	Tipo	Etiquetas	Uso
customer_support_tickets_total	Counter	region, issue_type	Volumen de tickets por tipo
product_views_total	Counter	region, product_id	Popularidad de productos
conversion_rate_percent	Gauge	region	Tasa de conversión carrito → compra
🧪 Consultas PromQL de ejemplo para Grafana:
# Tickets de soporte por tipo
sum by (issue_type) (customer_support_tickets_total)

# Vistas por producto y región
sum by (product_id, region) (product_views_total)

# Conversión por región
conversion_rate_percent

![alt text](DASHBOARD.png)



📊 Tickets por tipo
![alt text](total_tickets_.png)

📈 Vistas por producto
![alt text](total_vistas_productos.png)

📉 Conversión por región (Gauge)
![alt text](query_conversion_porcentaje.png)


✅ Conclusión

La implementación de observabilidad en este sistema:

Permite visualizar en tiempo real el estado del negocio digital

Identifica problemas en checkout, pagos o performance

Facilita la toma de decisiones basada en datos

Permite controlar costos operativos:

Tasa de errores backend

Uso de recursos en infraestructura

Devoluciones, soporte y reembolsos

Este enfoque de monitoreo proactivo y por métricas de negocio (más allá del CPU o RAM) proporciona una ventaja competitiva real y habilita modelos predictivos a futuro.