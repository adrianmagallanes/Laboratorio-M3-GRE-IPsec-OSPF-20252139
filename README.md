# Laboratorio M3 · GRE sobre IPsec con IKEv2 y OSPF

![Portada del proyecto final de Seguridad de Redes](imagenes/portada.jpg)

[Repositorio del proyecto en GitHub](https://github.com/adrianmagallanes/Laboratorio-M3-GRE-IPsec-OSPF-20252139)

[Ver el video demostrativo del proyecto final en YouTube](https://youtu.be/3c_Lfa8GaVw)

**Autor:** Adrian Magallanes · **Matrícula:** 2025-2139 · **Asignatura:** Seguridad de Redes · **Entorno:** GNS3

## Propósito del laboratorio

Conectar dos sedes a través de un ISP simulado mediante un túnel GRE protegido con IPsec. GRE transporta el tráfico entre las redes privadas y la vecindad OSPF; IPsec cifra ese tráfico en la WAN. El laboratorio integra segmentación con VLAN, router-on-a-stick, DHCP y NAT con exclusión del tráfico entre sedes.

## Topología

![Diagrama de la topología y direccionamiento del laboratorio](imagenes/01-topologia.svg)

La sede A utiliza un router Cisco c7200, un switch IOSvL2 y dos clientes Ubuntu. La sede B utiliza otro c7200 y un cliente Kali Linux. El ISP es un Cisco c2691. En GNS3 los nodos se llaman `ISP`, `Sede-A`, `Sede-B`, `SW-Multicapa`, `PC-USUARIOS-1`, `PC-USUARIOS-2` y `PC-3`; sus hostnames de IOS se muestran en la tabla siguiente. Aunque el switch aparece como “SW-Multicapa” en GNS3, en este diseño funciona en capa 2 y los gateways están en Sede-A.

## Tabla de direccionamiento

| Equipo | Interfaz o segmento | Dirección IPv4 | Máscara | Gateway o siguiente salto |
|---|---|---|---|---|
| ISP-2139 | Fa0/0, hacia A | 198.51.100.1/30 | 255.255.255.252 | Red conectada |
| ISP-2139 | Fa0/1, hacia B | 203.0.113.1/30 | 255.255.255.252 | Red conectada |
| Sede-A-2139 | Fa0/0, WAN | 198.51.100.2/30 | 255.255.255.252 | 198.51.100.1 |
| Sede-A-2139 | Fa1/0.10, VLAN 10 | 10.21.39.1/26 | 255.255.255.192 | Gateway de VLAN 10 |
| Sede-A-2139 | Fa1/0.20, VLAN 20 | 10.21.39.65/26 | 255.255.255.192 | Gateway de VLAN 20 |
| Sede-A-2139 | Tunnel0 | 10.21.39.193/30 | 255.255.255.252 | Peer 10.21.39.194 |
| Sede-B-2139 | Fa0/0, WAN | 203.0.113.2/30 | 255.255.255.252 | 203.0.113.1 |
| Sede-B-2139 | Fa1/0, LAN B | 10.21.39.129/26 | 255.255.255.192 | Gateway de LAN B |
| Sede-B-2139 | Tunnel0 | 10.21.39.194/30 | 255.255.255.252 | Peer 10.21.39.193 |
| SW-A-2139 | Gi0/0 | Troncal VLAN 10 y 20 | No aplica | Sin IP de gestión configurada |
| PC-USUARIOS-1 | Gi0/1 del switch, VLAN 10 | 10.21.39.10/26, DHCP | 255.255.255.192 | 10.21.39.1 |
| PC-USUARIOS-2 | Gi0/2 del switch, VLAN 20 | 10.21.39.74/26, DHCP | 255.255.255.192 | 10.21.39.65 |
| PC-3, Kali Linux | LAN B | 10.21.39.130/26 en eth0 | 255.255.255.192 | 10.21.39.129, primer salto observado |

Kali muestra `10.21.39.130/26` en `eth0` y recibe cuatro respuestas de `10.21.39.129`. El traceroute de la sección 7 identifica ese router como primer salto hacia Ubuntu.

![Dirección y prefijo de eth0 en Kali y ping al router](imagenes/kali-eth0.png)

| Segmento | Red | Hosts utilizables | Broadcast |
|---|---|---|---|
| VLAN 10 | 10.21.39.0/26 | 10.21.39.1–10.21.39.62 | 10.21.39.63 |
| VLAN 20 | 10.21.39.64/26 | 10.21.39.65–10.21.39.126 | 10.21.39.127 |
| LAN B | 10.21.39.128/26 | 10.21.39.129–10.21.39.190 | 10.21.39.191 |
| GRE | 10.21.39.192/30 | 10.21.39.193–10.21.39.194 | 10.21.39.195 |

## Descripción de lo implementado y evidencias

Las capturas PNG originales se muestran junto a las pruebas correspondientes. Las figuras SVG son **representaciones SVG de salidas reales exportadas de las consolas** y del análisis de la captura de red; no son capturas de pantalla originales. Los registros completos se conservan en [evidencias/](evidencias). El diagrama es una representación del diseño. Los relojes de IOS pueden mostrar fechas distintas de la hora local del autor.

### 1. Conectividad WAN e ISP

El ISP solo conoce los dos enlaces WAN conectados directamente. No tiene rutas hacia las LAN privadas. Las sedes usan rutas estáticas por defecto hacia el ISP. La prueba desde `198.51.100.2` hacia `203.0.113.2` respondió **5/5**.

![Interfaces y tabla de rutas reales del ISP](imagenes/02-isp.svg)

![Rutas del ISP](imagenes/210817.png)

![Pruebas reales de conectividad WAN e inter-VLAN](imagenes/03-conectividad.svg)

![Ping desde Ubuntu](imagenes/193944.png)

### 2. VLAN, troncal y router-on-a-stick

Se crearon las VLAN **10 (USUARIOS_10)** y **20 (USUARIOS_20)**. Gi0/1 y Gi0/2 son puertos de acceso; Gi0/0 es un troncal 802.1Q hacia Fa1/0 del router, con VLAN 10 y 20 permitidas. Las subinterfaces Fa1/0.10 y Fa1/0.20 proporcionan el enrutamiento entre VLAN. Ambas pruebas hacia los clientes desde el gateway de la otra VLAN respondieron **5/5**.

![VLAN activas y troncal 802.1Q del switch](imagenes/04-vlan-troncal.svg)

### 3. Asignación DHCP

Sede-A entrega direcciones de `10.21.39.0/26` y `10.21.39.64/26`, con gateways `.1` y `.65`. Se excluyen `.1–.9` y `.65–.73`. Las concesiones activas observadas fueron **10.21.39.10** y **10.21.39.74**.

![Subinterfaces y concesiones DHCP activas](imagenes/05-dhcp.svg)

![Concesiones DHCP](imagenes/194001.png)

### 4. Túnel GRE protegido

Tunnel0 conecta `10.21.39.193/30` con `10.21.39.194/30`. Sus extremos WAN son `198.51.100.2` y `203.0.113.2`. Se configuraron MTU IP **1400**, MSS TCP **1360** y `tunnel protection ipsec profile IPSEC-M3`. Se observó el túnel **up/up** y el transporte **GRE/IP** protegido por IPsec.

![Salida real del túnel GRE y su protección IPsec](imagenes/06-gre.svg)

![Configuración inicial de Tunnel0](imagenes/204755.png)

### 5. IKEv2 e IPsec

IKEv2 negocia **AES-CBC-256, SHA-256 y Diffie-Hellman grupo 14**, con autenticación por clave precompartida. Las asociaciones IKEv2 están en **READY**. Para los datos, el transform-set usa **ESP AES-256 con HMAC-SHA y modo transport**; SHA-256 corresponde a IKEv2. Las SA IPsec están **ACTIVE** y registran paquetes cifrados y descifrados en ambos sentidos, con cero errores de envío y recepción en las salidas consultadas.

![Asociaciones IKEv2 READY en ambas sedes](imagenes/07-ikev2.svg)

![Asociaciones IPsec ACTIVE y contadores de cifrado](imagenes/08-ipsec.svg)

### 6. OSPF autenticado sobre GRE

Se usa el proceso **2139**, área **0**, router IDs `1.1.1.1` y `2.2.2.2`, tipo de red punto a punto y autenticación **message-digest MD5**, clave ID 1. Todas las interfaces son pasivas por defecto salvo Tunnel0. La vecindad está **FULL**: A aprende `10.21.39.128/26` y B aprende `10.21.39.0/26` y `10.21.39.64/26` por el túnel.

![Vecinos FULL y rutas OSPF de ambas sedes](imagenes/09-ospf-rutas.svg)

![Caída del túnel y pérdida de la vecindad OSPF](imagenes/210620.png)

![Recuperación de la vecindad FULL y las rutas](imagenes/210701.png)

![Autenticación message-digest habilitada en Tunnel0](imagenes/10-ospf-autenticacion.svg)

![Autenticación OSPF en Sede A](imagenes/210449.png)

### 7. Comunicación entre sedes

Desde el gateway de la LAN B (`10.21.39.129`) se hicieron pings a los clientes `10.21.39.10` y `10.21.39.74`: ambos respondieron **5/5**. Desde A, el ping con origen `10.21.39.1` al gateway B también respondió **5/5**. Estas son pruebas desde routers hacia clientes y gateways; no se presentan como una prueba nueva PC a PC.

![Pruebas reales desde la sede B hacia ambos clientes de la sede A](imagenes/11-entre-sedes.svg)

![Ping y traceroute desde Kali hacia Ubuntu en la VLAN 10](imagenes/210540.png)

### 8. NAT con exclusión del tráfico privado

Cada sede tiene PAT sobre su interfaz WAN. Las ACL `NAT-SEDE-A` y `NAT-SEDE-B` excluyen el tráfico entre las redes privadas y permiten traducir los demás destinos. El `deny` de estas ACL evita la traducción; no bloquea por sí mismo el tráfico. Se observaron coincidencias en la exclusión de A y traducciones de `10.21.39.130` a `203.0.113.2` en B. La existencia de traducciones no demuestra acceso completo a Internet; el ISP de esta topología es simulado.

![ACL de exclusión y traducciones NAT observadas](imagenes/12-nat.svg)

La captura de Sede-B muestra la traducción ICMP de `10.21.39.130` a `203.0.113.2` para el ping a `198.51.100.1`. El registro JSON también conserva traducciones UDP al puerto 53.

![Traducción ICMP en Sede-B](imagenes/nat-icmp-sede-b.png)

![Traducción NAT en Sede A](imagenes/204030.png)

### 9. Tráfico ESP en el enlace WAN

Se analizó la captura real del enlace ISP Fa0/0 ↔ Sede-A Fa0/0 con TShark. El análisis guardado contiene **3,915 tramas**, entre ellas **3,212 paquetes ESP** y **32 paquetes IKE/ISAKMP**. La muestra muestra ESP entre las dos IP WAN y números de secuencia crecientes. La captura incluye sesiones anteriores, por lo que los SPI de la muestra pueden diferir de las SA consultadas después. La ausencia de GRE u OSPF visibles en esta captura, junto con las SA activas, respalda la protección del túnel.

![Análisis de protocolos y muestra de paquetes ESP de la captura real](imagenes/13-wan-esp.svg)

![Tráfico WAN capturado en Wireshark](imagenes/210105.png)

## Configuraciones por equipo

| Equipo | Archivo |
|---|---|
| ISP-2139 | [configs/ISP.cfg](configs/ISP.cfg) |
| Sede-A-2139 | [configs/Sede-A.cfg](configs/Sede-A.cfg) |
| Sede-B-2139 | [configs/Sede-B.cfg](configs/Sede-B.cfg) |
| SW-A-2139 | [configs/SW-Multicapa.cfg](configs/SW-Multicapa.cfg) |

Son exportaciones de `show running-config`, con las claves precompartidas y MD5 sustituidas por `<REEMPLAZAR_EN_LABORATORIO>`. Antes de reutilizarlas hay que introducir claves coincidentes en ambas sedes. El archivo del switch incorpora explícitamente las VLAN y sus nombres, verificados con `show vlan brief`, porque su base de VLAN no aparece completa en esta exportación de running-config. Estos bloques añadidos están identificados con comentarios.

## Organización del repositorio

| Ruta | Contenido |
|---|---|
| `README.md` | Propósito, topología, direccionamiento, implementación e imágenes incrustadas |
| `configs/` | Un archivo por cada equipo de red |
| `imagenes/` | Diagrama y evidencias visuales SVG |
| `evidencias/` | Salidas de consola TXT/JSON y análisis de la captura |
| `scripts/` | Script utilizado para representar las salidas como imágenes |
| `docs/VERIFICACION.md` | Comandos, resultados y límites de la comprobación |

## Reproducción

1. Crear los nodos y enlaces del diagrama con imágenes compatibles de IOS e IOSvL2.
2. Configurar el ISP, el switch y las sedes con sus archivos, sustituyendo los marcadores de claves.
3. Configurar DHCP en los clientes A y la LAN `10.21.39.128/26` en el cliente B.
4. Comprobar WAN, concesiones DHCP, Tunnel0, SA IKEv2/IPsec, vecinos y rutas OSPF.
5. Ejecutar las pruebas entre sedes y observar ESP en el enlace WAN.

Consultar [la guía de verificación](docs/VERIFICACION.md). No se incluyen imágenes IOS ni discos de máquinas virtuales.
