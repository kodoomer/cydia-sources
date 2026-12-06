import time
from typing import Any
import requests
import re

class SavePageNow:
    def __init__(self, url: str) -> None:
        self.original_url: str = url
        self.job_id: str | None = None
        self.timestamp: str | None = None
        
    def save(self) -> None:
        print('saving')
        r = requests.post(
            'https://web.archive.org/save/' + self.original_url,
            {'url': self.original_url, 'capture_all': 'on'},
            headers={'Content-Type': 'application/x-www-form-urlencoded'}
        )
        if r.status_code != 200:
            raise Exception("Could not archive URL")
        job_id: re.Match = re.search(r'spn.watchJob\("(spn2-[a-f0-9]+)"', r.text)
        if not job_id:
            raise Exception("Could not find job ID")
        self.job_id = job_id.groups()[0]
                
    def status(self) -> dict[str, Any]:
        print('checking status')
        r = requests.get('https://web.archive.org/save/status/' + self.job_id).json()
        if r['status'] == 'success':
            self.timestamp = r['timestamp']
        return r
    
    def wait(self, timeout=None) -> None:  
        start = time.time()      
        while True:
            if timeout:
                if time.time() - start > timeout * 1000:
                    raise TimeoutError
            time.sleep(3.5)
            status = self.status()
            if status['status'] != 'pending':
                print('done', status['status'])
                break
            
    @property
    def url(self) -> str | None:
        if not self.timestamp:
            return None
        return 'https://web.archive.org/web/' + self.timestamp + '/' + self.original_url
