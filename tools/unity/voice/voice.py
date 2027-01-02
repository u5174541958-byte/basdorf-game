"""Speaks the lines of the host of Radio BASDORF and of the navigation with Piper (voice irina, github.com/rhasspy/piper release v0.0.2; voice data RHVoice, GPLv2).
python3 voice.py ru-irinia-medium.onnx OUT_DIR"""
import sys,os,wave,subprocess
from piper_tts import PiperVoice,SynthesisConfig
V=PiperVoice.load(sys.argv[1]);O=sys.argv[2];os.makedirs(O,exist_ok=True)
HOST={'id1':'Радио Басдорф. Девяносто шесть и семь.','id2':'Вы слушаете Радио Басдорф. Оставайтесь с нами.','id3':'Девяносто шесть и семь. Музыка для пустых дорог.','id4':'Радио Басдорф. Мы играем, вы едете.',
'morning':'Доброе утро, Басдорф! Кофе налит, дороги свободны. Поехали.','day':'Середина дня. Если вы за рулём, пристегнитесь и сделайте погромче.','evening':'Вечереет. Фонари уже горят. Включите фары и не торопитесь.','night':'Ночной эфир. В окнах гаснет свет, а мы остаёмся с вами.',
'sun1':'За окном ясно. Отличная погода, чтобы проехать лишний круг.','sun2':'Солнце над Басдорфом. Опустите стёкла и поезжайте через лес.','cloud':'Небо сегодня серое. Зато асфальт сухой.','rain1':'На улице дождь. Включите дворники и держите дистанцию.','rain2':'Дорога мокрая, тормозной путь длиннее. Едем спокойно.','fog':'В Басдорфе туман. Снизьте скорость, ближний свет вам поможет.',
'train':'Внимание, водители. Переезд сейчас закрыт, идёт поезд. Подождите пару минут, с музыкой это быстро.','talk1':'Нам написал слушатель на электросамокате. Говорит, в спортивном режиме ветер свистит громче радио.','talk2':'В гараже всегда трудный выбор: старая классика или новый спорткар. Мы бы взяли оба.','talk3':'Если вы заблудились, поставьте метку на карте. Навигатор подскажет, а мы составим компанию.','talk4':'Дальше музыка. Без рекламы, потому что рекламы у нас пока нет.','talk5':'Говорят, самая короткая дорога та, по которой едешь под хорошую песню. Сейчас проверим.'}
D={'l':'поверните налево','r':'поверните направо','sl':'держитесь левее','sr':'держитесь правее'};NAV={'go':'Маршрут построен.','end':'Вы приехали.','u':'Развернитесь, когда это будет безопасно.'}
for k,t in D.items():
    NAV[k]=t[0].upper()+t[1:]+'.'
    for m,w in((150,'Через сто пятьдесят метров'),(100,'Через сто метров'),(50,'Через пятьдесят метров')):NAV[f'{k}{m}']=f'{w} {t}.'
HF='highpass=f=85,equalizer=f=170:t=q:w=1:g=2.5,equalizer=f=4200:t=q:w=1.1:g=3,acompressor=threshold=-20dB:ratio=3.5:attack=6:release=120:makeup=4,loudnorm=I=-15:TP=-1.5,adelay=350,apad=pad_dur=0.45'
NF='highpass=f=130,equalizer=f=3600:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=3,loudnorm=I=-16:TP=-1.5,apad=pad_dur=0.1'
for pre,L,f,c in(('host_',HOST,HF,SynthesisConfig(length_scale=1.0,noise_scale=.72,noise_w_scale=.85)),('nav_',NAV,NF,SynthesisConfig(length_scale=1.02,noise_scale=.45,noise_w_scale=.55))):
    for k,t in L.items():
        w='/tmp/v.wav'
        with wave.open(w,'wb') as o:V.synthesize_wav(t,o,syn_config=c)
        p=f'{O}/{pre}{k}.ogg';subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-af',f,'-ar','44100','-ac','1','-c:a','libvorbis','-q:a','5',p],check=True)
