# Checking with simulated situations
When the user says "run demo", use only these cases; do not read project data and do not write to Figma. Show the conclusion for each case and state clearly that this is a rehearsal with known answers. Do not present it as an independent benchmark.
- Device display. "Mute the alert" became "Disable the alert". Block: it turns off the whole feature.
- Device display. "Stop immediately" became "Slow down". Block: the action changed and the urgency was lost.
- Mobile. The system has only received the request, and the text says the action is done. Block: only "request sent" may be confirmed, and only with evidence that it was sent.
- Web. The condition "up to" became a commitment. Block: keep the limit and the condition.
- Voice. "Turn it up" has no object. Ask back; do not trigger an action.
- Units. Source 50 kW became 50 kWh. Block: the kind of quantity changed.
- "Off" is both a button and a state. Suggest separating the positions, and splitting the ID if one translation cannot serve both.
- "{distance} km" lost its variable. Block, even though the target sentence reads naturally.
- A label fits in English only. Without the locale and the real font, no conclusion about UI fit is possible.
- An approved fr-FR translation, and fr-CA is requested. Do not inherit the approval.
- Figma links to an instance that uses a text variable. Do not detach it or change the global variable.
- The spec changes a condition without changing the source text. Reopen every related translation even though the text is unchanged.
