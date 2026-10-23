"""Stable camera failure codes shared by the USB helper and local panel."""
import json

MARKER = 'BTU_HOST_ERROR '


class CameraConnectionError(RuntimeError):
    def __init__(self, code, port='kamera'):
        self.code = code
        messages = {
            'port_busy': f'{port} açılamadı: erişim engelli veya başka bir program kullanıyor. Diğer kamera ekranını ya da seri monitörü kapat. Yeniden firmware yüklemek bu kilidi çözmez.',
            'device_missing': f'{port} bulunamadı. Kamera USB bağlantısını ve güncel COM numarasını kontrol et.',
            'usb_io': 'Kamera ile USB iletişimi kesildi. Bağlantı ve kablo kontrol edilmeli; işlem tamamlanmadı.',
            'status_timeout': 'USB portu açıldı fakat kamera durum yanıtı gelmedi. Kartın çalışma durumu veya yüklü yazılımı kontrol edilmeli.',
            'camera_not_ready': 'Kart yanıt verdi fakat kamera başlatılamamış. Fotoğraf alınmadı.',
            'protocol_mismatch': 'Kartın komut yanıtı BTU paneliyle uyumlu değil. Kullanılan kamera uygulaması ve firmware sürümü eşleştirilmeli; otomatik yükleme yapılmadı.',
            'capture_timeout': 'Kamera çekim veya fotoğraf aktarımı süresinde yanıtı tamamlayamadı. Yeni fotoğraf kaydedilmedi.',
            'invalid_image': 'Kameradan eksik ya da bozuk fotoğraf geldi. Bu görüntü tanımaya gönderilmedi.',
            'flash_off_unconfirmed': 'Flaşın kapandığına dair kart yanıtı alınamadı. Kapanma durumu bilinmiyor; başarılı çekim bildirilmedi.',
            'helper_failed': 'Kamera yardımcı işlemi tamamlanamadı. Ayrıntı hizmet kaydında; yeniden yazılım yüklemek gerektiği henüz belirlenmedi.',
        }
        super().__init__(messages.get(code, messages['helper_failed']))


def from_helper(stdout, stderr, port):
    for line in reversed((stderr + '\n' + stdout).splitlines()):
        if line.startswith(MARKER):
            try:
                payload = json.loads(line[len(MARKER):])
                return CameraConnectionError(payload['code'], port)
            except (ValueError, KeyError, TypeError):
                pass
    # Compatibility with older helpers which only emit tracebacks.
    combined = stdout + '\n' + stderr
    if 'PermissionError' in combined or 'Access is denied' in combined:
        return CameraConnectionError('port_busy', port)
    if 'FileNotFoundError' in combined:
        return CameraConnectionError('device_missing', port)
    return CameraConnectionError('helper_failed', port)
