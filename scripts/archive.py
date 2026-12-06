import enum
import requests
import wayback
import debian_repo
import os
import itertools
import time
import sys


def get_wayback(func):
    def new_get(url, *args, timeout=None, stream=False, **kwargs):
        if args or kwargs:
            print('fail', args, kwargs)
            return requests._get(url, *args, timeout=timeout, stream=stream, **kwargs)
        requests.get = requests._get
        try:
            saver = wayback.SavePageNow(url)
            saver.save()
            saver.wait()
        except Exception as e:
            requests.get = new_get
            raise e
        requests.get = new_get
        return requests._get(saver.url, timeout=timeout)
        
    def wrapper(*args, **kwargs):
        requests._get = requests.get
        requests.get = new_get
        print('replaced get')
        try:
            r = func(*args, **kwargs)
        except Exception as e:
            requests.get = requests._get
            raise e
        return r
    
    return wrapper


def get_path(path, distribution, component, architecture, file):
    if distribution:
        path = os.path.join(os.path.join(path, 'dists'), distribution)
        if component:
            path = os.path.join(path, component)
        if architecture:
            path = os.path.join(path, 'binary-' + architecture)
    if not os.path.exists(path):
        os.makedirs(path)
    return os.path.join(path, file)
    

# @get_wayback
def archive(repo, folder, dist=None, component=None, arch=None, has_icon=False):
    path = get_path(folder, dist, None, None, 'Release')
    if not os.path.exists(path):
        release = debian_repo.release(repo, dist)
        with open(path, 'w') as file:
            file.write(release)
            
    if has_icon:
        path = get_path(folder, dist, None, None, 'CydiaIcon.png')
        if not os.path.exists(path):
            icon = requests.get(debian_repo.get_url(repo, dist, None, None, 'CydiaIcon.png'))
            with open(path, 'wb') as file:
                file.write(icon.content)
    
    path = get_path(folder, dist, component, arch, 'Packages')
    if not os.path.exists(path):
        packages = debian_repo.packages(repo, dist, component, arch)
        with open(path, 'w') as file:
            file.write(packages) 
    else:
        with open(path, 'r') as file:
            packages = file.read()
        
    packages = list(map(debian_repo.parse, packages.split('\n\n')))
    for n, pkg in enumerate(packages):
        if not pkg:
            continue
        print(n, '/', len(packages))
        path = os.path.join(folder, pkg['Filename'])
        if not os.path.exists(os.path.dirname(path)):
            os.makedirs(os.path.dirname(path))
        if not os.path.exists(path):
            try:
                deb = requests.get(debian_repo.urljoin(repo, pkg['Filename'].strip('./')), stream=True)
                with open(path, 'wb') as file:
                    for chunk in deb.iter_content(2048):
                        file.write(chunk)
            except (ConnectionError, KeyboardInterrupt, requests.RequestException) as e:
                if os.path.exists(path):
                    os.unlink(path)
                print(os.path.basename(path), 'failed')
                print(repr(e))
                if isinstance(e, KeyboardInterrupt):
                    raise e
                continue
        
    
# archive('https://hyi.cydia.litten.ca/', 'hyi.cydia.litten.ca', None, None, 'iphoneos-arm', True)
archive(*sys.argv[1:])
