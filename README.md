# Undervisited Radar entry

main.py reads /input/<id>.in and writes /output/<id>.out as {"ranked": [...]}.
The id comes from INPUT_ID, then argv[1], then the single file in /input.

Method: platform drift (median last-7 / first-7 day ratio of established games)
returns an empty list in clearly weak weeks. Each eligible game is projected over
30 days from its median last-3-day level (spike robust), recent growth, favorites
ratio and session length. Spikes that are fading score 0. Up to 10 games are listed
if the projection clears a threshold that is lower in drifting-up weeks.
Constants were fitted on the 12 practice snapshots with a coarse grid.
