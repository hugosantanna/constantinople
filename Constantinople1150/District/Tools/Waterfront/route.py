"""Prepare the full district's seven portrait camera stops in a separate review folder."""
import json
from pathlib import Path
import sys

TOOLS=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(TOOLS))
import traveller_trial


def write(folder):
    stops=traveller_trial.street()
    # The collision surface of the open lawn on the full HagiaSophia map
    # is lower than the tribunal paving used in the initial camera study.
    # The other four positions already land within a centimetre.
    for stop in stops:
        if stop[0] in ('Court','Waist','Standing'):
            stop[3]=-.737
    folder.mkdir(parents=True,exist_ok=True)
    target=folder/'TravellerStreet.json'
    text=json.dumps(dict(stops=stops),indent=2)+'\n'
    if target.exists() and target.read_text('utf-8-sig')!=text:
        raise FileExistsError(target)
    target.write_text(text,encoding='utf8')
    print(target)


if __name__=='__main__':
    write(TOOLS.parent/'Checks/Waterfront/Routes')
