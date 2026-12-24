#!/bin/zsh
# Geeft GitHub elk half uur een seintje om een ronde van de koude-mailmachine te
# draaien (workflow leadgen-mail.yml). Waarom: GitHub start geplande rondes maar
# 2 a 3 keer per dag, terwijl het dagbudget 30 tot 44 mails is en een ronde er
# hooguit 12 verstuurt. Staat de Mac uit, dan draait GitHub's eigen planning
# gewoon door. Geen dubbele mail mogelijk: alleen een seintje als er geen ronde
# loopt of wacht, en de machine zelf bepaalt per dagrooster wat er uitgaat.
# Gebouwd 28-09-2026, zie docs/team-notes.md.
#
# 24-12-2026: zonder internet stond hier "ronde loopt al (onbekend)" en was de
# beurt voorbij; de koude mail lag zo een ochtend stil zonder dat het opviel.
# Nu heet een storing een storing, en probeert hij binnen dezelfde beurt elke
# 2 minuten opnieuw. Is GitHub wel bereikbaar maar weigert gh (bv. verlopen
# login), dan komt er een punt in de escalatiewachtrij.
export PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin
LOG="$HOME/Library/Application Support/omnivaleur/leadmachine_seintje.log"
ESCALEREN="$HOME/Projects/omnivaleur/scripts/escaleren.py"
REPO=danieldk04/omnivaleur
POGINGEN=12
WACHT=120
noteer() { echo "$(date '+%d-%m %H:%M') $1" >> "$LOG" }

for poging in {1..$POGINGEN}; do
  nu=$((10#$(date +%H%M)))
  if [ $nu -lt 800 ] || [ $nu -gt 2130 ]; then exit 0; fi
  if bezig=$(gh run list -R $REPO --workflow=leadgen-mail.yml --limit 5 --json status --jq '[.[] | select(.status != "completed")] | length' 2>&1) && [[ "$bezig" == <-> ]]; then
    if [ "$bezig" != "0" ]; then
      noteer "ronde loopt al ($bezig), geen seintje"
      uitslag=ok; break
    fi
    if fout=$(gh workflow run leadgen-mail.yml -R $REPO -f opdracht=tick 2>&1); then
      noteer "seintje gegeven (poging $poging)"
      uitslag=ok; break
    fi
  else
    fout="$bezig"
  fi
  if curl -s -o /dev/null -m 10 https://api.github.com; then uitslag=geweigerd; else uitslag=offline; fi
  [ $poging -eq 1 ] && noteer "STORING ($uitslag): ${${fout//$'\n'/ }[1,200]}; blijft proberen"
  [ $poging -lt $POGINGEN ] && sleep $WACHT
done

if [ "$uitslag" != ok ]; then
  noteer "seintje MISLUKT na $POGINGEN pogingen ($uitslag)"
  if [ "$uitslag" = geweigerd ]; then
    python3.13 "$ESCALEREN" melden --bron leadmachine-seintje --sleutel leadmachine-seintje --urgentie vandaag \
      --tekst "Het seintje voor de koude mail wordt door GitHub geweigerd terwijl het internet werkt. Mogelijk is de GitHub-login op de Mac verlopen." >> "$LOG" 2>&1
  fi
fi
tail -n 400 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"
