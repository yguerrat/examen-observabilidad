import time
import random
import argparse
from prometheus_client import CollectorRegistry, Gauge, Counter, Histogram, push_to_gateway

# 1. REGISTRY E INICIALIZACIÓN
registry = CollectorRegistry()

# --- DEFINICIÓN DE MÉTRICAS ---

# Métricas de Negocio
ECOM_REVENUE_TOTAL = Counter('ecom_revenue_total', 'Total revenue generated.', ['job', 'instance', 'region', 'gateway'], registry=registry)
ECOM_ORDERS_PAID_TOTAL = Counter('ecom_orders_paid_total', 'Total number of paid orders.', ['job', 'instance', 'region'], registry=registry)
ECOM_CART_CREATED_TOTAL = Counter('ecom_cart_created_total', 'Total number of carts created.', ['job', 'instance', 'region'], registry=registry)
FUNNEL_STEP_TOTAL = Counter('funnel_step_total', 'Count of users reaching a funnel step.', ['job', 'instance', 'region', 'step'], registry=registry)
PAYMENT_REQUEST_TOTAL = Counter('payment_request_total', 'Total payment requests.', ['job', 'instance'], registry=registry)
PAYMENT_SUCCESS_TOTAL = Counter('payment_success_total', 'Total successful payments.', ['job', 'instance', 'gateway'], registry=registry)
PAYMENT_REFUND_TOTAL = Counter('payment_refund_total', 'Total number of refunds processed.', ['job', 'instance'], registry=registry)

# Métricas de Logística y Soporte
SHIPPING_TIME_SECONDS = Histogram(
    'shipping_time_seconds', 
    'Time from dispatch to customer delivery.', 
    ['job', 'instance', 'region'], 
    buckets=[3600, 10800, 21600, 43200, 86400, 172800, 345600], 
    registry=registry
)
SHIPPING_ORDER_RETURNED_TOTAL = Counter('shipping_order_returned_total', 'Total number of orders returned.', ['job', 'instance', 'region'], registry=registry)

CUSTOMER_SUPPORT_TICKETS_TOTAL = Counter(
    'customer_support_tickets_total',
    'Total support tickets received.',
    ['job', 'instance', 'region', 'issue_type'],
    registry=registry
)

# Métricas de Producto y Conversión
PRODUCT_VIEWS_TOTAL = Counter(
    'product_views_total',
    'Total product views by region.',
    ['job', 'instance', 'region', 'product_id'],
    registry=registry
)

CONVERSION_RATE_PERCENT = Gauge(
    'conversion_rate_percent',
    'Conversion rate (orders/cart created) by region.',
    ['job', 'instance', 'region'],
    registry=registry
)

# Métricas de Backend y Errores
API_REQUESTS_TOTAL = Counter('api_requests_total', 'Total count of API requests.', ['job', 'instance', 'service'], registry=registry)
API_ERRORS_TOTAL = Counter('api_errors_total', 'Total count of API errors by HTTP code.', ['job', 'instance', 'service', 'code'], registry=registry)
API_LATENCY_SECONDS = Histogram('api_latency_seconds', 'API request latency.', ['job', 'instance', 'service'], registry=registry)

# Métricas de Infraestructura y Colas
QUEUE_PROCESSING_SIZE = Gauge('queue_processing_size', 'Current size of the processing queue.', ['job', 'instance', 'queue'], registry=registry)
DB_QUERY_TIME_SECONDS = Histogram(
    'db_query_time_seconds', 
    'Database query execution latency.', 
    ['job', 'instance'], 
    buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0], 
    registry=registry
)
CACHE_HIT_RATIO = Gauge('cache_hit_ratio', 'Ratio of cache hits to total requests.', ['job', 'instance', 'cache_name'], registry=registry)
DB_CONNECTIONS_ACTIVE = Gauge('db_connections_active', 'Number of active database connections.', ['job', 'instance', 'pool'], registry=registry)

# Métricas de Frontend (UX)
FRONTEND_PAGE_LOAD_SECONDS = Histogram(
    'frontend_page_load_seconds', 
    'Time taken to load the page.', 
    ['job', 'instance'], 
    buckets=[0.5, 1.0, 2.5, 5.0, 10.0], 
    registry=registry
)
FRONTEND_JS_ERRORS_TOTAL = Counter(
    'frontend_js_errors_total', 
    'Total count of JavaScript errors detected.', 
    ['job', 'instance'], 
    registry=registry
)

# Métricas de Hardware (Host)
CPU_USAGE_PERCENT = Gauge('cpu_usage_percent', 'Current CPU usage percentage.', ['job', 'instance'], registry=registry)
MEMORY_USAGE_BYTES = Gauge('memory_usage_bytes', 'Current memory usage in bytes.', ['job', 'instance'], registry=registry)

# Constantes
REGIONS = ['US-East', 'EU-West', 'APAC']
SERVICES = ['orders', 'checkout', 'products', 'users']
GATEWAYS = ['stripe', 'paypal', 'adp']

# --- SIMULACIÓN DE DATOS ---
def simulate_ecommerce_traffic(job_name, instance_name):
    for region in REGIONS:
        carts = random.randint(100, 200)
        ECOM_CART_CREATED_TOTAL.labels(job=job_name, instance=instance_name, region=region).inc(carts)
        FUNNEL_STEP_TOTAL.labels(job=job_name, instance=instance_name, region=region, step='cart_created').inc(carts)

        checkouts = random.randint(30, 80)
        FUNNEL_STEP_TOTAL.labels(job=job_name, instance=instance_name, region=region, step='checkout_start').inc(checkouts)

        orders_paid = random.randint(int(checkouts * 0.3), int(checkouts * 0.7))
        ECOM_ORDERS_PAID_TOTAL.labels(job=job_name, instance=instance_name, region=region).inc(orders_paid)
        FUNNEL_STEP_TOTAL.labels(job=job_name, instance=instance_name, region=region, step='order_paid').inc(orders_paid)

        revenue = orders_paid * random.uniform(20.0, 150.0)

        for gateway in GATEWAYS:
            rev_share = revenue * 0.6 if gateway == 'stripe' else revenue * 0.2
            ECOM_REVENUE_TOTAL.labels(job=job_name, instance=instance_name, region=region, gateway=gateway).inc(rev_share * 100)
            PAYMENT_SUCCESS_TOTAL.labels(job=job_name, instance=instance_name, gateway=gateway).inc(rev_share / 50)
            PAYMENT_REQUEST_TOTAL.labels(job=job_name, instance=instance_name).inc(rev_share / 50 + random.randint(0, 2))

        # Productos
        for product_id in ['P001', 'P002', 'P003', 'P004']:
            views = random.randint(500, 2000)
            PRODUCT_VIEWS_TOTAL.labels(job=job_name, instance=instance_name, region=region, product_id=product_id).inc(views)

        # Soporte
        for issue_type in ['payment', 'delivery', 'account', 'other']:
            tickets = random.randint(0, 5)
            CUSTOMER_SUPPORT_TICKETS_TOTAL.labels(job=job_name, instance=instance_name, region=region, issue_type=issue_type).inc(tickets)

        # Conversión
        if carts > 0:
            rate = (orders_paid / carts) * 100
            CONVERSION_RATE_PERCENT.labels(job=job_name, instance=instance_name, region=region).set(rate)

    for service in SERVICES:
        requests = random.randint(500, 1000)
        API_REQUESTS_TOTAL.labels(job=job_name, instance=instance_name, service=service).inc(requests)

        for _ in range(requests):
            API_LATENCY_SECONDS.labels(job=job_name, instance=instance_name, service=service).observe(random.uniform(0.05, 0.4))

        API_ERRORS_TOTAL.labels(job=job_name, instance=instance_name, service=service, code='500').inc(int(requests * 0.02))
        API_ERRORS_TOTAL.labels(job=job_name, instance=instance_name, service=service, code='503').inc(int(requests * 0.005))

    for _ in range(random.randint(100, 300)):
        DB_QUERY_TIME_SECONDS.labels(job=job_name, instance=instance_name).observe(random.uniform(0.005, 0.15))

    QUEUE_PROCESSING_SIZE.labels(job=job_name, instance=instance_name, queue='orders').set(random.randint(0, 150))
    QUEUE_PROCESSING_SIZE.labels(job=job_name, instance=instance_name, queue='shipment').set(random.randint(0, 50))

    for _ in range(random.randint(400, 600)):
        FRONTEND_PAGE_LOAD_SECONDS.labels(job=job_name, instance=instance_name).observe(random.uniform(0.8, 4.0))

    FRONTEND_JS_ERRORS_TOTAL.labels(job=job_name, instance=instance_name).inc(random.randint(1, 5))
    CPU_USAGE_PERCENT.labels(job=job_name, instance=instance_name).set(random.uniform(10.0, 75.0))
    MEMORY_USAGE_BYTES.labels(job=job_name, instance=instance_name).set(random.randint(500_000_000, 2_000_000_000))

    for region in REGIONS:
        SHIPPING_TIME_SECONDS.labels(job=job_name, instance=instance_name, region=region).observe(random.uniform(86400, 259200))
        SHIPPING_ORDER_RETURNED_TOTAL.labels(job=job_name, instance=instance_name, region=region).inc(random.randint(1, 5))

    PAYMENT_REFUND_TOTAL.labels(job=job_name, instance=instance_name).inc(random.randint(1, 10))
    CACHE_HIT_RATIO.labels(job=job_name, instance=instance_name, cache_name="products").set(random.uniform(0.90, 0.99))
    CACHE_HIT_RATIO.labels(job=job_name, instance=instance_name, cache_name="users").set(random.uniform(0.70, 0.85))
    DB_CONNECTIONS_ACTIVE.labels(job=job_name, instance=instance_name, pool="main").set(random.randint(10, 50))
    DB_CONNECTIONS_ACTIVE.labels(job=job_name, instance=instance_name, pool="reports").set(random.randint(1, 5))

# --- MAIN ---

def main():
    parser = argparse.ArgumentParser(description="Simulador de métricas E-commerce y Pushgateway.")
    parser.add_argument('--pushgateway', type=str, default="http://localhost:9091", help='URL del Pushgateway')
    parser.add_argument('--job', type=str, default="ecommerce_job", help='Nombre del Job')
    parser.add_argument('--instance', type=str, default="ecommerce-sim-1", help='Nombre de la instancia')
    parser.add_argument('--interval', type=int, default=10, help='Intervalo en segundos')
    parser.add_argument('--one-shot', action='store_true', help='Ejecutar una sola vez (para pruebas visuales)')
    args = parser.parse_args()

    if args.one_shot:
        print(f"🧪 Ejecutando simulación única para Job: {args.job}, Instance: {args.instance}")
        simulate_ecommerce_traffic(args.job, args.instance)
        push_to_gateway(
            args.pushgateway.replace("http://", "").replace("/", ""),
            job=args.job,
            registry=registry,
            grouping_key={'instance': args.instance}
        )
        print(f"✅ [{time.strftime('%H:%M:%S')}] Métricas ficticias enviadas correctamente al Pushgateway.")
    else:
        print(f"🚀 Iniciando simulación contínua para Job: {args.job}, Instance: {args.instance}")
        print(f"🔗 Pushgateway: {args.pushgateway} (Intervalo: {args.interval}s)")

        while True:
            try:
                simulate_ecommerce_traffic(args.job, args.instance)
                push_to_gateway(
                    args.pushgateway.replace("http://", "").replace("/", ""),
                    job=args.job,
                    registry=registry,
                    grouping_key={'instance': args.instance}
                )
                print(f"✅ [{time.strftime('%H:%M:%S')}] Métricas enviadas correctamente al Pushgateway.")
            except Exception as e:
                print(f"❌ Error al enviar métricas: {e}")
            time.sleep(args.interval)

if __name__ == '__main__':
    main()