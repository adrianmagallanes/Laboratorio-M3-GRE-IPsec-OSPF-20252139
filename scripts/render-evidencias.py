"""Representa salidas reales de consola como SVG; no genera resultados de pruebas."""
from pathlib import Path
import json
from html import escape

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / 'imagenes'
IMAGES.mkdir(exist_ok=True)

def load(name):
    return json.loads((ROOT / 'evidencias' / name).read_text(encoding='utf-8-sig'))

def image(name, title, text):
    lines = text.expandtabs(4).strip().splitlines()
    width = max(1000, max(map(len, lines), default=0) * 9 + 60)
    height = len(lines) * 21 + 112
    nodes = ''.join(f'<text x="28" y="{88+i*21}" xml:space="preserve">{escape(line)}</text>' for i,line in enumerate(lines))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title, quote=True)}">
<rect width="{width}" height="{height}" rx="12" fill="#101827"/>
<rect width="{width}" height="58" rx="12" fill="#1f3046"/>
<text x="28" y="25" font-family="Arial,sans-serif" font-size="17" font-weight="bold" fill="#ffffff">{escape(title)}</text>
<text x="28" y="46" font-family="Arial,sans-serif" font-size="12" fill="#b9ccdf">LABORATORIO M3 · 2025-2139 · SALIDA REAL EXPORTADA, REPRESENTACIÓN SVG</text>
<g font-family="Consolas,DejaVu Sans Mono,monospace" font-size="14" fill="#e1ebf5">{nodes}</g>
</svg>'''
    (IMAGES / name).write_text(svg, encoding='utf8')

def join(*parts):
    return '\n\n'.join(parts)

a=load('Sede-A-comandos.json'); b=load('Sede-B-comandos.json')
sw=load('SW-Multicapa-comandos.json'); isp=load('ISP-comandos.json')
ap=load('Sede-A-pruebas.json'); bp=load('Sede-B-pruebas.json')
image('02-isp.svg','ISP · interfaces WAN y redes conectadas',join(*isp.values()))
image('03-conectividad.svg','Conectividad WAN e inter-VLAN · pings reales',join(*(ap[k] for k in ['ping 203.0.113.2 source 198.51.100.2','ping 10.21.39.10 source 10.21.39.65','ping 10.21.39.74 source 10.21.39.1'])))
image('04-vlan-troncal.svg','Switch · VLAN 10/20 y troncal 802.1Q',join(sw['show vlan brief'],sw['show interfaces trunk']))
image('05-dhcp.svg','Sede A · direccionamiento y concesiones DHCP',join(a['show ip interface brief'],a['show ip dhcp binding']))
image('06-gre.svg','Sede B · GRE/IP protegido por IPsec',b['show interfaces Tunnel0'])
image('07-ikev2.svg','IKEv2 · asociaciones READY en ambas sedes',join(a['show crypto ikev2 sa detail'],b['show crypto ikev2 sa detail']))
image('08-ipsec.svg','IPsec · SA activas y contadores bidireccionales',join(a['show crypto ipsec sa'],b['show crypto ipsec sa']))
an='show ip ospf neighbor'+a['show ip ospf neighbor'].split('show ip ospf neighbor')[-1]
image('09-ospf-rutas.svg','OSPF · vecinos FULL y rutas privadas por Tunnel0',join(an,ap['show ip route ospf'],b['show ip ospf neighbor'],bp['show ip route ospf']))
image('10-ospf-autenticacion.svg','OSPF · autenticación message-digest, clave ID 1',join(a['show ip ospf interface Tunnel0'],b['show ip ospf interface Tunnel0']))
image('11-entre-sedes.svg','LAN B → clientes de VLAN 10 y VLAN 20 · 5/5',join(bp['ping 10.21.39.10 source 10.21.39.129'],bp['ping 10.21.39.74 source 10.21.39.129'],ap['ping 10.21.39.129 source 10.21.39.1']))
nat='\n'.join(bp['show ip nat translations'].splitlines()[:8])+'\n[Extracto: primeras seis traducciones; salida completa en el JSON original]'
image('12-nat.svg','NAT · ACL de exclusión y traducciones observadas',join(a['show access-lists'],b['show access-lists'],a['show ip nat statistics'],nat))
phs=(ROOT/'evidencias'/'wan-protocolos.txt').read_text(encoding='utf-8-sig')
esp=(ROOT/'evidencias'/'wan-esp.txt').read_text(encoding='utf-8-sig')
image('13-wan-esp.svg','Captura WAN · protocolos y muestra ESP',join('TShark - jerarquía de protocolos de la captura real',phs,'Muestra ESP: trama / IP origen / IP destino / SPI / secuencia',esp))
print('Generadas 12 evidencias SVG a partir de los registros reales.')
