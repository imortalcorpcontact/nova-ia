"""Lecteur USB série du boîtier COMMAND-9 (Pico)."""
import os, threading, time
class Command9Listener:
    def __init__(self, callback, port=None, baudrate=115200):
        self.callback=callback; self.port=port or os.environ.get('COMMAND9_PORT'); self.baudrate=baudrate
        self._stop=threading.Event(); self._thread=None; self._serial=None
    def _find_port(self, serial):
        if self.port: return self.port
        ports=list(serial.tools.list_ports.comports())
        candidates=[p.device for p in ports if any(k in (p.description or '').lower() for k in ('pico','usb serial','usb-serial')) or 'ttyacm' in p.device.lower() or 'ttyusb' in p.device.lower()]
        if len(candidates)==1: return candidates[0]
        if len(ports)==1: return ports[0].device
        raise RuntimeError('Port introuvable/ambigu. Configure COMMAND9_PORT. Ports: '+str([p.device for p in ports]))
    def start(self):
        try: import serial; import serial.tools.list_ports
        except ImportError as e: raise RuntimeError('Installe pyserial : pip install pyserial') from e
        port=self._find_port(serial); self._serial=serial.Serial(port,self.baudrate,timeout=.25); time.sleep(1.5)
        self._stop.clear(); self._thread=threading.Thread(target=self._read_loop,daemon=True); self._thread.start(); print('[COMMAND-9] Connecté :',port)
    def _read_loop(self):
        while not self._stop.is_set():
            try:
                line=self._serial.readline().decode('utf-8',errors='ignore').strip()
                if line.startswith('CMD:'):
                    try: n=int(line.split(':',1)[1])
                    except ValueError: continue
                    if 1<=n<=9: self.callback(n)
            except Exception as e:
                if not self._stop.is_set(): print('[COMMAND-9] USB:',e)
                break
    def stop(self):
        self._stop.set()
        if self._serial and self._serial.is_open: self._serial.close()
        if self._thread and self._thread.is_alive(): self._thread.join(timeout=1)
