from app.config import AppConfig
from app.game_service import GameService
from app import pretty_printer as pp
HELP='Commands: /help /save /state /log /reset /quit /world /npcs /factions /locations /threads /events /schema /validate-last /npc <id> /faction <id> /location <id> /thread <id> /event <id> /summary /memory /audit'
class GameLoop:
    def __init__(self,config:AppConfig): self.service=GameService(config); self.data=self.service.data
    def run(self):
        print('\n=== AI Text RPG MVP 0.5 Console ==='); pp.show_state(self.service.data)
        while True:
            raw=input('\n> '); cmd=raw.strip().split()[0].lower() if raw.strip() else ''
            if cmd=='/help': print(HELP)
            elif cmd in {'/quit','quit','exit'}: self.service.manager.save_all(self.service.data); print('Saved. Goodbye.'); return
            elif cmd=='/save': self.service.manager.save_all(self.service.data); print('Saved.')
            elif cmd=='/reset': self.service.reset('RESET'); print('Reset.')
            elif cmd.startswith('/'):
                res=self.service.run_console_command(raw); print(res.get('text'))
            else:
                res=self.service.process_player_action(raw); print('\n'+res['narration'])
