from time import time

from IPython import embed
from tqdm import tqdm

import settings
from intro import intro
from letopisets import Letopisets
from vseved import Vseved


start = time()

intro()
v = Vseved()
letopisets = Letopisets(settings.DBPATH)
letopisets.podgotov_bazu()

for f in tqdm(v.provedi(settings.DATADIR)):
    letopisets.zapishi(f)

letopisets.sohrani()

print(letopisets.tablitsa())

for path, error in letopisets.oshibki():
    print(f"Ошибка: {path}: {error}")

print(f"Итого в базе: {letopisets.skolko()} файлов, с ошибками: {len(letopisets.oshibki())}.")
print(f"Время работы: {time()-start} секунд.")

if settings.EMBED:
    embed()

letopisets.zakroi()
