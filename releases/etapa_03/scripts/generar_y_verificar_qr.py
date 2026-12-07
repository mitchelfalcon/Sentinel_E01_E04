"""QR locales; verificación HTTP opcional, no presume que el video exista."""
import argparse,qrcode,requests
from common import ROOT,dump_json
from qrcode.constants import ERROR_CORRECT_Q
REPO='https://github.com/mitchelfalcon/Sentinel_E01_E04'
TARGETS={'QR_01_Repositorio_GitHub_SENTINEL':REPO,'QR_02_Video_Demostrativo_60s':REPO+'#video-demostrativo'}
def main(check=False):
    report=[]
    for name,url in TARGETS.items():
        qr=qrcode.QRCode(error_correction=ERROR_CORRECT_Q,box_size=12,border=4);qr.add_data(url);qr.make(fit=True);qr.make_image(fill_color='black',back_color='white').save(ROOT/'qr'/f'{name}.png')
        r={'target':url,'http_status':None,'state':'sin comprobacion HTTP local','fragment_present':None}
        if check:
            try:
                response=requests.get(url,timeout=12);r['http_status']=response.status_code;r['state']='HTTP OK' if response.ok else 'HTTP no OK'
                if '#' in url:r['fragment_present']='video-demostrativo' in response.text;r['state']+='; ancla no equivale a video publicado'
            except requests.RequestException as e:r['state']='no verificable: '+str(e)
        report.append(r)
    dump_json('qr/estado_verificacion_local.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check-http',action='store_true');main(p.parse_args().check_http)
