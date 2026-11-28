import asyncio
import websockets
import json
import ssl
import socket
from datetime import datetime

connected_clients = set()

# State Lelang Terpusat di Server
auction_state = {
    "item": "MacBook Pro M3 16GB/512GB (Unit Lelang)",
    "highest_bid": 10000000,
    "highest_bidder": "Belum ada penawar",
    "total_bids": 0
}

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

async def broadcast(payload_dict):
    if connected_clients:
        message = json.dumps(payload_dict)
        await asyncio.gather(
            *[client.send(message) for client in connected_clients],
            return_exceptions=True
        )

async def auction_handler(websocket):
    connected_clients.add(websocket)
    username = "Peserta"
    try:
        async for raw_message in websocket:
            try:
                data = json.loads(raw_message)
            except json.JSONDecodeError:
                await websocket.send(json.dumps({
                    "type": "error",
                    "message": "Format data JSON tidak valid."
                }))
                continue

            msg_type = data.get("type")

            # 1. Peserta bergabung ke ruang lelang
            if msg_type == "join":
                username = data.get("username", "Anonim").strip() or "Anonim"
                print(f"[+] {username} terhubung via WSS dari {websocket.remote_address}")
                
                # Kirim kondisi lelang terbaru khusus ke klien yang baru masuk
                await websocket.send(json.dumps({
                    "type": "state_update",
                    "data": auction_state,
                    "online_users": len(connected_clients)
                }))

                # Beritahu semua klien
                await broadcast({
                    "type": "system",
                    "message": f"{username} bergabung ke ruang lelang.",
                    "online_users": len(connected_clients)
                })

            # 2. Peserta mengajukan penawaran (Bid)
            elif msg_type == "bid":
                try:
                    bid_amount = int(data.get("amount", 0))
                except (ValueError, TypeError):
                    bid_amount = 0

                if bid_amount > auction_state["highest_bid"]:
                    auction_state["highest_bid"] = bid_amount
                    auction_state["highest_bidder"] = username
                    auction_state["total_bids"] += 1
                    waktu = datetime.now().strftime("%H:%M:%S")

                    print(f"[BID] {username} menawar Rp {bid_amount:,} ({waktu})")

                    await broadcast({
                        "type": "state_update",
                        "data": auction_state,
                        "online_users": len(connected_clients),
                        "log": f"[{waktu}] {username} mengajukan tawaran Rp {bid_amount:,}"
                    })
                else:
                    # Tolak tawaran jika <= harga tertinggi saat ini
                    await websocket.send(json.dumps({
                        "type": "error",
                        "message": f"Tawaran ditolak! Harus lebih tinggi dari Rp {auction_state['highest_bid']:,}"
                    }))

            # 3. Reset Lelang (Untuk keperluan demo di depan dosen)
            elif msg_type == "reset":
                auction_state["highest_bid"] = 10000000
                auction_state["highest_bidder"] = "Belum ada penawar"
                auction_state["total_bids"] = 0
                print(f"[RESET] Lelang di-reset oleh {username}")

                await broadcast({
                    "type": "state_update",
                    "data": auction_state,
                    "online_users": len(connected_clients),
                    "log": f"[SISTEM] Lelang di-reset ke harga awal Rp 10,000,000 oleh {username}"
                })

    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        connected_clients.discard(websocket)
        print(f"[-] {username} keluar dari ruang lelang.")
        await broadcast({
            "type": "system",
            "message": f"{username} meninggalkan ruang lelang.",
            "online_users": len(connected_clients)
        })

async def main():
    # Konfigurasi Enkripsi TLS/SSL
    ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ssl_context.load_cert_chain(certfile="cert.pem", keyfile="key.pem")

    local_ip = get_local_ip()
    port = 8765

    async with websockets.serve(auction_handler, "0.0.0.0", port, ssl=ssl_context):
        print("=" * 55)
        print(f"[*] Secure WebSocket Server (WSS) AKTIF!")
        print(f"[*] Akses Lokal   : wss://localhost:{port}")
        print(f"[*] Akses Jaringan: wss://{local_ip}:{port}")
        print("=" * 55)
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())