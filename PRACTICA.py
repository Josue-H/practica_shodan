

import requests
from collections import defaultdict


API_KEY   = "EiL84p16WqefeBNeQ4Y8745l8PG3Fz0P5oW3DhJHnhF9A1EO"  
CARNET    = "1990-21-17608"
NOMBRE    = "Josué Anibal Cochojil Hernández"
CURSO     = "Seguridad y Auditoría de Sistemas"
SECCION   = "B"

CIUDAD    = "Guatemala"  
EXTRA     = None       # ej.: 'port:80' o None para no agregar filtros
PAGINAS   = 1         

URL = "https://leakix.net/search"

def construir_query():
    base = '(country:"Guatemala")'
    partes = [base]
    if CIUDAD:
        partes.append(f'(geoip.city_name:"{CIUDAD}")')
    if EXTRA:
        if " org:" in (" " + EXTRA.lower() + " "):
            raise ValueError("El uso de org: está prohibido por el enunciado.")
        partes.append(f'({EXTRA})')
    return " AND ".join(partes)

def main():
    if not API_KEY or API_KEY.startswith("PON_AQUI_"):
        print("[X] Configura tu API_KEY en el archivo antes de ejecutar.")
        return

    q = construir_query()

    print("\n=== METADATOS DEL PROYECTO ===")
    print(f"Carnet:  {CARNET}")
    print(f"Nombre:  {NOMBRE}")
    print(f"Curso:   {CURSO}")
    print(f"Sección: {SECCION}")
    print("==============================\n")

    print("Consulta a ejecutar:")
    print(" ", q, "\n")

    headers = {"accept": "application/json", "api-key": API_KEY}
    unique_ips = set()
    port_to_ips = defaultdict(set)
    total = 0

    for page in range(max(PAGINAS, 1)):
        params = {"scope": "service", "page": page, "q": q}
        r = requests.get(URL, headers=headers, params=params, timeout=60)
        if r.status_code != 200:
            print(f"[X] Error HTTP {r.status_code}: {r.text}")
            break

        data = r.json()
        hits = data if isinstance(data, list) else data.get("results", [])
        if not hits:
            if page == 0:
                print("No se obtuvieron resultados para la consulta.")
            break

        for h in hits:
            ip   = h.get("ip") or (h.get("endpoint") or {}).get("ip")
            port = h.get("port") or (h.get("endpoint") or {}).get("port")
            trans = (h.get("endpoint") or {}).get("transport", "-")
            proto = h.get("protocol") or "-"
            geo   = h.get("geoip") or {}
            city  = geo.get("city_name") or "-"
            ctry  = geo.get("country_name") or "-"
            title = (h.get("http") or {}).get("title") if isinstance(h.get("http"), dict) else None
            product = (h.get("service") or {}).get("product") if isinstance(h.get("service"), dict) else None

            print("=" * 80)
            print(f"IP: {ip or '-'}  |  Puerto: {port or '-'} / {trans}  |  Proto: {proto}  |  Producto: {product or '-'}")
            print(f"Título HTTP: {title or '-'}")
            print(f"Ubicación: {city}, {ctry}")
            print("=" * 80)

            if ip:
                unique_ips.add(ip)
                if port is not None:
                    try:
                        port_to_ips[int(port)].add(ip)
                    except:
                        pass
            total += 1

        if len(hits) < 100:
            break 

    if total > 0:
        print("\n===== RESUMEN =====")
        print(f"Total de direcciones IP identificadas (únicas): {len(unique_ips)}")
        print("Total de IPs por puerto abierto (únicas por puerto):")
        for p in sorted(port_to_ips):
            print(f"  - Puerto {p}: {len(port_to_ips[p])} IPs")
        print("===================\n")

if __name__ == "__main__":
    main()
