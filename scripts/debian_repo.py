import gzip
import bz2
import lzma
import requests


def urljoin(url, component):
    return url.strip('/') + '/' + component.strip('/')


def fetch(url):
    for ext, dec in [
        ['', lambda v: v],
        ['.bz2', lambda v: bz2.decompress(v)],
        ['.gz', lambda v: gzip.decompress(v)],
        ['.lzma', lambda v: lzma.decompress(v)]
    ]:
        print('trying', url + ext)
        r = requests.get(url + ext)
        if r.status_code == 404:
            continue
        return dec(r.content).decode()
    raise Exception('file not found / unknown compression') 


def parse(data):
    result = {}
    for i in data.splitlines():
        if i.startswith(' '):
            continue
        if not i:
            continue
        key, val = i.split(': ', 1)
        if key in ['Components', 'Architectures']:
            val = val.split()
        if key in ['Tag', 'Depends', 'Conflicts', 'Replaces', 'Provides', 'Author']:
            val = val.split(', ')
        result[key] = val
    return result


def get_url(url, distribution=None, component=None, architecture=None, file=None):
    if distribution:
        url = urljoin(urljoin(url, 'dists'), distribution)
        if component:
            url = urljoin(url, component)
    if architecture:
        url = urljoin(url, 'binary-' + architecture)
    if file:
        url = urljoin(url, file)
    return url


def release(url, distribution=None):
    url = get_url(url, distribution, 'Release')
    r = fetch(url)
    return r


def packages(url, distribution=None, component=None, architecture=None):
    url = get_url(url, distribution, component, architecture, 'Packages')
    r = fetch(url)
    return r
