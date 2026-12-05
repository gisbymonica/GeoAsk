from pathlib import Path
from jinja2 import Environment,FileSystemLoader
def build(folder:Path,manifest:dict):
 html=Environment(loader=FileSystemLoader(Path(__file__).parent/'templates')).get_template('incident_report.html').render(m=manifest)
 (folder/'report.html').write_text(html,encoding='utf8')
