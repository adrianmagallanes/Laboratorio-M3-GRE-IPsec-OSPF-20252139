# Verificación del laboratorio

Las salidas de `evidencias/*-comandos.json` y `*-pruebas.json` se obtuvieron directamente de los equipos activos mediante sus consolas GNS3. Los TXT conservan las consultas principales. Las imágenes SVG son representaciones de esos registros, con títulos descriptivos; no simulan ventanas de una aplicación. No se modificó la configuración de red para obtener las evidencias. Se utilizó `enable` en el switch y se deshabilitó la paginación de las sesiones de consulta.

| Componente | Comando | Resultado observado |
|---|---|---|
| WAN | `show ip interface brief` y ping WAN | Interfaces up/up; 5/5 respuestas |
| ISP | `show ip route` | Solo las dos redes WAN conectadas |
| VLAN | `show vlan brief` | VLAN 10 y 20 activas, puertos Gi0/1 y Gi0/2 |
| Troncal | `show interfaces trunk` | Gi0/0, 802.1Q, VLAN 10 y 20 |
| DHCP | `show ip dhcp binding` | 10.21.39.10 y 10.21.39.74 |
| GRE | `show interfaces Tunnel0` | up/up; GRE/IP; protección IPsec |
| IKEv2 | `show crypto ikev2 sa detail` | READY, AES-CBC-256, SHA256, DH14, PSK |
| IPsec | `show crypto ipsec sa` | ACTIVE; cifrado y descifrado; cero errores |
| OSPF | `show ip ospf neighbor` | FULL en ambas sedes |
| Autenticación | `show ip ospf interface Tunnel0` | Message digest authentication enabled, key ID 1 |
| Enrutamiento | `show ip route ospf` | Redes privadas remotas por Tunnel0 |
| Inter-VLAN | Ping desde cada gateway al cliente de la otra VLAN | 5/5 en ambos casos |
| Entre sedes | Pings desde LAN B a ambos clientes A | 5/5 en ambos casos |
| NAT | `show access-lists`, `show ip nat statistics`, `show ip nat translations` | ACL de exclusión, contadores y traducciones observadas |
| Captura WAN | TShark, jerarquía de protocolos y filtro `esp` | 3,212 ESP; 32 IKE/ISAKMP |

## Comandos de consulta

En los routers de sede:

```ios
show ip interface brief
show interfaces Tunnel0
show crypto ikev2 sa detail
show crypto ipsec sa
show ip ospf neighbor
show ip ospf interface Tunnel0
show ip route ospf
show access-lists
show ip nat statistics
show ip nat translations
```

En el switch:

```ios
show vlan brief
show interfaces trunk
show interfaces status
```

En Sede-A:

```ios
show ip dhcp binding
ping 203.0.113.2 source 198.51.100.2
ping 10.21.39.129 source 10.21.39.1
ping 10.21.39.10 source 10.21.39.65
ping 10.21.39.74 source 10.21.39.1
```

En Sede-B:

```ios
ping 10.21.39.10 source 10.21.39.129
ping 10.21.39.74 source 10.21.39.129
show arp
```

Para analizar una captura local del enlace WAN:

```bash
tshark -r captura-wan.pcap -q -z io,phs
tshark -r captura-wan.pcap -Y esp -T fields -e frame.number -e ip.src -e ip.dst -e esp.spi -e esp.sequence
```

## Alcance y reproducción

Las comprobaciones actuales no repitieron una caída del túnel ni cambiaron claves para forzar errores. Tampoco se presenta como verificado el acceso completo a Internet ni una prueba nueva entre las consolas de dos PCs. PC-3 se identifica como 10.21.39.130 mediante ARP y NAT; su máscara y gateway se indican como los previstos por el diseño, sin afirmar que se exportó la configuración del sistema operativo.

La captura WAN se inició antes de las consultas en vivo y contiene sesiones anteriores. Los SPI de la muestra no tienen que coincidir con las SA posteriores. La captura completa también contiene tráfico de gestión; se publican las estadísticas guardadas del análisis y una muestra ESP, no el archivo original completo.

Los archivos de configuración conservan el estado observado, incluido el uso de IOS heredado y los servicios HTTP del switch. La publicación documenta el laboratorio; no constituye una plantilla de endurecimiento para producción. Las claves se sustituyeron por marcadores y deben configurarse antes de reproducir el túnel y OSPF.
