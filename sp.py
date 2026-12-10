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

print(letopisets.tablitsa())

for record in letopisets.oshibki():
    print(f"Ошибка: {record['path']}: {record['error']}")

print(f"Итого обработано: {letopisets.skolko()} файлов, с ошибками: {len(letopisets.oshibki())}.")
print(f"Время работы: {time()-start} секунд.")

if settings.EMBED:
    embed()

letopisets.zakroi()
