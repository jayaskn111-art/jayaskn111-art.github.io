"""शिक्षकों के काम के वीडियो की सूची बनाता है (videos.json)।"""
import json, re, sys, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

CHANNEL = 'https://www.youtube.com/@JaydeepRaghuTechFun'
YES = re.compile(r'शिक्षक|टीचर|teacher|\btet\b|पात्रता|आयकर|income tax|वेतन|एरियर|डाक|स्कूल|school|शाला|कक्षा|परीक्षा|\brsk\b|ifmis|\bifms\b|\bmdm\b|आदेश|पोर्टल|portal|क्रमोन्नति|पदोन्नति|udise|समग्र', re.I)
NO = re.compile(r'😂|🤣|comedy|कॉमेडी|funny|motivation|prank', re.I)

def get(u):
    q = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Accept-Language': 'hi,en', 'Cookie': 'SOCS=CAI'})
    return urllib.request.urlopen(q, timeout=30).read().decode('utf-8', 'replace')

def alive(v):
    try:
        get('https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote('https://www.youtube.com/watch?v=' + v, safe=''))
        return True
    except urllib.error.HTTPError as e:
        return e.code not in (400, 401, 403, 404)
    except Exception:
        return True

def pick(xml):
    n = {'a': 'http://www.w3.org/2005/Atom', 'y': 'http://www.youtube.com/xml/schemas/2015'}
    all_ = [[e.findtext('y:videoId', '', n), e.findtext('a:title', '', n)] for e in ET.fromstring(xml).findall('a:entry', n)]
    return [x for x in all_ if YES.search(x[1]) and not NO.search(x[1])], {x[0] for x in all_}

def main(path):
    old = json.load(open(path, encoding='utf-8'))
    m = re.search(r'"(?:externalId|channelId)":"(UC[\w-]{22})"', get(CHANNEL))
    if not m:
        sys.exit('channel id not found')
    new, seen = pick(get('https://www.youtube.com/feeds/videos.xml?channel_id=' + m[1]))
    out = new + [x for x in old if x[0] not in seen and alive(x[0])]
    if out:
        json.dump(out[:30], open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(new), 'new list,', len(out), 'total')

if __name__ == '__main__':
    main(sys.argv[1])
