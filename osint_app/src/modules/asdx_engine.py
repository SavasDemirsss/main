"""
asdx_engine.py

Başlangıç seviye prototip: Dinamik (recursive) OSINT zinciri için modüler Python motoru.
Bu dosya tek başına çalıştırılabilir bir demo sağlar; gerçek veri kaynakları ve API'ler
ile entegrasyon yapmak için yer tutucular (placeholders) ve kolay genişletme noktaları içerir.

Kullanım:
    python asdx_engine.py

Notlar:
- Gerçek HTTP istekleri veya üçüncü taraf araç entegrasyonları (theHarvester, Sherlock vb.)
  yerine örnek (mock) aramalar kullanır. Gerçek entegre etmeler için ilgili fonksiyonları
  gerçek API/CLI çağrılarıyla değiştirin.
- Oturum verileri data/session.json içinde saklanır.

Gereksinimler (requirements):
- Python 3.8+
- requests
- networkx (görselleştirme için, opsiyonel)

"""

import re
import json
import os
import time
import logging
from typing import Dict, List, Any, Set

# Setup basic logging
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s - %(message)s')
logger = logging.getLogger('asdx')

DATA_DIR = 'data'
SESSION_FILE = os.path.join(DATA_DIR, 'session.json')


# -----------------------------
# Utilities
# -----------------------------
class Utils:
    @staticmethod
    def ensure_data_dir():
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)

    @staticmethod
    def save_session(session: Dict[str, Any]):
        Utils.ensure_data_dir()
        with open(SESSION_FILE, 'w', encoding='utf-8') as f:
            json.dump(session, f, indent=2, ensure_ascii=False)
        logger.debug('Session saved to %s', SESSION_FILE)

    @staticmethod
    def load_session() -> Dict[str, Any]:
        Utils.ensure_data_dir()
        if not os.path.exists(SESSION_FILE):
            return {"nodes": [], "edges": [], "seen": []}
        with open(SESSION_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)

    @staticmethod
    def extract_emails(text: str) -> List[str]:
        return re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)

    @staticmethod
    def extract_usernames(text: str) -> List[str]:
        # basit: @username veya /username veya username patterns
        users = re.findall(r'@([a-zA-Z0-9_.-]{3,30})', text)
        users += re.findall(r'/(?:u/)?([a-zA-Z0-9_.-]{3,30})', text)
        return list(set(users))

    @staticmethod
    def extract_urls(text: str) -> List[str]:
        return re.findall(r'https?://[^\s,]+', text)


# -----------------------------
# Scraper Module (real web scraping)
# -----------------------------
try:
    import requests
    from bs4 import BeautifulSoup
    
    class ScraperModule:
        """Gerçek web sayfalarını çekip içerikinden bilgi çıkaran modül."""

        USER_AGENT = 'asdx-scraper/1.0 (+https://github.com/SavasDemirsss/asdx)'

        def __init__(self, timeout: int = 10):
            self.timeout = timeout
            self.session = requests.Session()
            self.session.headers.update({'User-Agent': self.USER_AGENT})

        def fetch(self, url: str) -> str:
            try:
                resp = self.session.get(url, timeout=self.timeout)
                resp.raise_for_status()
                return resp.text
            except Exception as e:
                logger.warning('Scraper fetch error for %s: %s', url, e)
                return ''

        def parse(self, html: str) -> Dict[str, Any]:
            soup = BeautifulSoup(html, 'html.parser')
            meta_desc = ''
            if soup.find('meta', attrs={'name': 'description'}):
                meta_desc = soup.find('meta', attrs={'name': 'description'}).get('content', '')
            if not meta_desc and soup.find('meta', attrs={'property': 'og:description'}):
                meta_desc = soup.find('meta', attrs={'property': 'og:description'}).get('content', '')

            texts = []
            for p in soup.find_all('p')[:20]:
                texts.append(p.get_text(strip=True))
            body_text = ' '.join(texts)

            links = [a.get('href') for a in soup.find_all('a', href=True)][:200]

            title = soup.title.string.strip() if soup.title and soup.title.string else ''

            bio_candidate = ' '.join([title, meta_desc, body_text])

            return {
                'title': title,
                'meta_description': meta_desc,
                'bio_candidate': bio_candidate,
                'links': links,
                'raw_text': body_text
            }

        def scrape_profile(self, url: str) -> Dict[str, Any]:
            logger.info('Scraper: scraping %s', url)
            html = self.fetch(url)
            if not html:
                return {}
            parsed = self.parse(html)
            emails = Utils.extract_emails(parsed.get('bio_candidate', ''))
            users = Utils.extract_usernames(parsed.get('bio_candidate', ''))
            urls = Utils.extract_urls(parsed.get('bio_candidate', ''))
            parsed.update({
                'extracted_emails': emails, 
                'extracted_usernames': users, 
                'extracted_urls': urls,
                'scraped_at': int(time.time())
            })
            return parsed

except ImportError:
    class ScraperModule:
        def __init__(self, timeout: int = 10):
            logger.warning("ScraperModule disabled - install requests and beautifulsoup4 to enable")
            
        def scrape_profile(self, url: str) -> Dict[str, Any]:
            logger.warning("ScraperModule disabled - install requests and beautifulsoup4 to enable web scraping")
            return {}


# -----------------------------
# Simple in-memory graph store
# -----------------------------
class GraphStore:
    def __init__(self):
        self.session = Utils.load_session()
        for k in ('nodes', 'edges', 'seen'):
            if k not in self.session:
                self.session[k] = []

    def add_node(self, node_type: str, value: str, source: str, extra: Dict[str, Any] = None):
        node = {
            'id': f"{node_type}:{value}",
            'type': node_type,
            'value': value,
            'source': source,
            'extra': extra or {},
            'timestamp': int(time.time())
        }
        if node['id'] not in [n['id'] for n in self.session['nodes']]:
            self.session['nodes'].append(node)
        return node

    def add_edge(self, from_node_id: str, to_node_id: str, relation: str):
        edge = {
            'from': from_node_id,
            'to': to_node_id,
            'relation': relation,
            'timestamp': int(time.time())
        }
        self.session['edges'].append(edge)

    def mark_seen(self, token: str):
        if token not in self.session['seen']:
            self.session['seen'].append(token)

    def has_seen(self, token: str) -> bool:
        return token in self.session['seen']

    def persist(self):
        Utils.save_session(self.session)

    def summary(self):
        return {
            'node_count': len(self.session['nodes']),
            'edge_count': len(self.session['edges']),
            'seen_count': len(self.session['seen'])
        }


# -----------------------------
# Modules: Social search (mock) and Recursive search controller
# -----------------------------
class SocialSearchModule:
    """Basit sosyal arama modülü (mock). Gerçek veri kaynakları ile değiştirin."""

    def search_by_username(self, username: str) -> Dict[str, Any]:
        logger.info('SocialSearch: arama yapılıyor -> %s', username)

        profiles = {
            'johnny95': {
                'platform': 'instagram',
                'profile_url': f'https://instagram.com/{username}',
                'bio': 'Love photography. Based in New York. Contact: johnny95@gmail.com',
                'followers': 1234
            },
            'alice99': {
                'platform': 'twitter',
                'profile_url': f'https://twitter.com/{username}',
                'bio': 'Engineer @ACME. Istanbul. hobby: hiking',
                'followers': 987
            }
        }

        if username in profiles:
            return profiles[username]
        else:
            return {
                'platform': 'unknown',
                'profile_url': f'https://example.com/{username}',
                'bio': f'Profile of {username}. No bio available.',
                'followers': 0
            }


# -----------------------------
# Recursive Search Engine with Social Media Support
# -----------------------------
class RecursiveSearchEngine:
    def __init__(self, store: GraphStore, max_depth: int = 3, scraper: ScraperModule = None):
        self.store = store
        self.max_depth = max_depth
        self.scraper = scraper
        self.social = SocialSearchModule()
        
        # Sosyal medya pattern'leri
        self.social_media_patterns = {
            'instagram': r'instagram\.com/([a-zA-Z0-9_.]+)',
            'twitter': r'(?:twitter|x)\.com/([a-zA-Z0-9_]+)',
            'facebook': r'facebook\.com/([a-zA-Z0-9.]+)',
            'linkedin': r'linkedin\.com/in/([a-zA-Z0-9-]+)',
            'github': r'github\.com/([a-zA-Z0-9-]+)',
            'youtube': r'youtube\.com/(?:@|channel/|c/)?([a-zA-Z0-9_-]+)',
            'tiktok': r'tiktok\.com/@([a-zA-Z0-9_.]+)'
        }

    def _is_social_media_url(self, url: str) -> bool:
        """URL'nin sosyal medya linki olup olmadığını kontrol et"""
        for platform, pattern in self.social_media_patterns.items():
            if re.search(pattern, url.lower()):
                return True
        return False

    def _process_social_url(self, url: str, depth: int, from_id: str):
        """Sosyal medya URL'sini işle"""
        try:
            # Platformu tespit et
            platform = None
            username = None
            
            for plat, pattern in self.social_media_patterns.items():
                match = re.search(pattern, url.lower())
                if match:
                    platform = plat
                    username = match.group(1)
                    break
            
            if platform and username:
                # Sosyal medya düğümü ekle
                social_node = self.store.add_node(
                    'social_media', 
                    f"{platform}:{username}", 
                    'url_input',
                    extra={
                        'platform': platform,
                        'username': username,
                        'url': url,
                        'platform_name': platform.capitalize()
                    }
                )
                self.store.add_edge(from_id, social_node['id'], 'social_profile')
                
                # Kullanıcı adı düğümü ekle ve kuyruğa al
                user_node = self.store.add_node('username', username, 'social_extraction')
                self.store.add_edge(social_node['id'], user_node['id'], 'contains_username')
                
                # Kullanıcı adını işle
                self._process_username_queue(username, depth, user_node['id'])
                
                logger.info(f"Social media processed: {platform} - {username}")
                
        except Exception as e:
            logger.error(f"Social URL processing error: {e}")

    def _process_username_queue(self, username: str, depth: int, from_id: str):
        """Kullanıcı adını kuyruğa ekle (yardımcı metod)"""
        # Kullanıcı adını kuyruğa ekle
        token = f"username:{username}"
        if not self.store.has_seen(token) and depth < self.max_depth:
            self.store.mark_seen(token)
            # Kuyruğa ekleme işlemi ana start metodunda yapılacak

    def start(self, input_value: str, input_type: str = 'username'):
        logger.info('RecursiveSearchEngine: Başlatılıyor input=%s type=%s', input_value, input_type)
        
        # Sosyal medya URL'si kontrolü
        if self._is_social_media_url(input_value):
            input_type = 'social_url'
        
        start_node = self.store.add_node(input_type, input_value, 'user_input')
        self.store.mark_seen(start_node['id'])

        queue = [(input_type, input_value, 0, start_node['id'])]

        while queue:
            item_type, item_value, depth, from_id = queue.pop(0)
            logger.debug('Queue pop: %s %s depth=%s', item_type, item_value, depth)
            
            if depth >= self.max_depth:
                logger.debug('Max depth reached for %s', item_value)
                continue

            token = f"{item_type}:{item_value}"
            if self.store.has_seen(token):
                logger.debug('Already seen %s', token)
                continue
            self.store.mark_seen(token)

            # Sosyal medya URL işleme
            if item_type == 'social_url':
                self._process_social_url(item_value, depth, from_id)
                continue

            if item_type == 'username':
                result = self.social.search_by_username(item_value)
                node = self.store.add_node('profile', result.get('profile_url'), 'social_search', extra=result)
                self.store.add_edge(from_id, node['id'], 'found_profile')

                if self.scraper and result.get('profile_url'):
                    try:
                        scraped_data = self.scraper.scrape_profile(result['profile_url'])
                        if scraped_data:
                            node['extra']['scraped_data'] = scraped_data
                            bio = scraped_data.get('bio_candidate', '')
                            emails = scraped_data.get('extracted_emails', [])
                            users = scraped_data.get('extracted_usernames', [])
                            urls = scraped_data.get('extracted_urls', [])
                            
                            logger.info('Scraped %s emails, %s usernames, %s urls from %s', 
                                      len(emails), len(users), len(urls), result['profile_url'])
                    except Exception as e:
                        logger.error('Scraping error for %s: %s', result['profile_url'], e)

                bio = result.get('bio', '')
                if node['extra'].get('scraped_data'):
                    bio += ' ' + node['extra']['scraped_data'].get('bio_candidate', '')
                
                emails = Utils.extract_emails(bio)
                users = Utils.extract_usernames(bio)
                urls = Utils.extract_urls(bio)

                for em in emails:
                    em_node = self.store.add_node('email', em, 'bio_extraction')
                    self.store.add_edge(node['id'], em_node['id'], 'contains_email')
                    queue.append(('email', em, depth + 1, em_node['id']))

                for u in users:
                    u_node = self.store.add_node('username', u, 'bio_extraction')
                    self.store.add_edge(node['id'], u_node['id'], 'mentions')
                    queue.append(('username', u, depth + 1, u_node['id']))

                for u in urls:
                    # Sosyal medya URL'leri için özel işleme
                    if self._is_social_media_url(u):
                        queue.append(('social_url', u, depth + 1, node['id']))
                    else:
                        url_node = self.store.add_node('url', u, 'bio_extraction')
                        self.store.add_edge(node['id'], url_node['id'], 'links_to')
                        queue.append(('url', u, depth + 1, url_node['id']))

            elif item_type == 'email':
                logger.info('Email module: arama yapiliyor -> %s', item_value)
                guessed_user = item_value.split('@')[0]
                guessed_node = self.store.add_node('username', guessed_user, 'email_guess')
                self.store.add_edge(from_id, guessed_node['id'], 'email_owner_guess')
                queue.append(('username', guessed_user, depth + 1, guessed_node['id']))

            elif item_type == 'url':
                logger.info('URL module: scraping -> %s', item_value)
                
                # Sosyal medya URL'leri için özel işleme
                if self._is_social_media_url(item_value):
                    self._process_social_url(item_value, depth, from_id)
                else:
                    if self.scraper:
                        try:
                            scraped_data = self.scraper.scrape_profile(item_value)
                            if scraped_data:
                                emails = scraped_data.get('extracted_emails', [])
                                users = scraped_data.get('extracted_usernames', [])
                                urls = scraped_data.get('extracted_urls', [])
                                
                                for em in emails:
                                    em_node = self.store.add_node('email', em, 'url_scrape')
                                    self.store.add_edge(from_id, em_node['id'], 'url_contains_email')
                                    queue.append(('email', em, depth + 1, em_node['id']))
                                
                                for u in users:
                                    u_node = self.store.add_node('username', u, 'url_scrape')
                                    self.store.add_edge(from_id, u_node['id'], 'url_mentions')
                                    queue.append(('username', u, depth + 1, u_node['id']))
                                
                                for u in urls:
                                    # Sosyal medya URL'leri için özel işleme
                                    if self._is_social_media_url(u):
                                        queue.append(('social_url', u, depth + 1, from_id))
                                    else:
                                        url_node = self.store.add_node('url', u, 'url_scrape')
                                        self.store.add_edge(from_id, url_node['id'], 'url_links_to')
                                        queue.append(('url', u, depth + 1, url_node['id']))
                                
                                logger.info('Scraped %s emails, %s usernames, %s urls from %s', 
                                          len(emails), len(users), len(urls), item_value)
                        except Exception as e:
                            logger.error('Scraping error for %s: %s', item_value, e)
                    else:
                        page_text = 'Contact me at hello@example.com. Also @alice99 mentioned.'
                        for em in Utils.extract_emails(page_text):
                            em_node = self.store.add_node('email', em, 'url_scrape')
                            self.store.add_edge(from_id, em_node['id'], 'url_contains_email')
                            queue.append(('email', em, depth + 1, em_node['id']))
                        for u in Utils.extract_usernames(page_text):
                            u_node = self.store.add_node('username', u, 'url_scrape')
                            self.store.add_edge(from_id, u_node['id'], 'url_mentions')
                            queue.append(('username', u, depth + 1, u_node['id']))

            else:
                logger.debug('No module for type %s', item_type)

            self.store.persist()

        logger.info('Arama tamamlandı. Özet: %s', self.store.summary())


# -----------------------------
# Controller / Engine wrapper
# -----------------------------
class Engine:
    def __init__(self, max_depth: int = 3, enable_scraper: bool = True):
        self.store = GraphStore()
        scraper = ScraperModule() if enable_scraper else None
        self.recursive = RecursiveSearchEngine(self.store, max_depth=max_depth, scraper=scraper)

    def run(self, input_value: str, input_type: str = 'username'):
        self.recursive.start(input_value, input_type)


# -----------------------------
# CLI demo
# -----------------------------
if __name__ == '__main__':
    print('\nASDX - Recursive OSINT Engine (demo)')
    print('----------------------------------')
    
    try:
        import requests
        import bs4
        scraper_available = True
        print('✓ Web scraping modülü aktif')
    except ImportError:
        scraper_available = False
        print('⚠️ Web scraping devre dışı - kurmak için: pip install requests beautifulsoup4')
    
    user_input = input('\nBaşlangıç olarak bir kullanıcı adı, e-posta veya sosyal medya linki girin: ').strip()
    
    # Input tipini otomatik belirle
    if '@' in user_input:
        itype = 'email'
    elif any(pattern in user_input.lower() for pattern in ['instagram.com', 'twitter.com', 'x.com', 'facebook.com', 'linkedin.com', 'github.com', 'youtube.com', 'tiktok.com']):
        itype = 'social_url'
    else:
        itype = 'username'

    engine = Engine(max_depth=3, enable_scraper=scraper_available)
    
    print(f'\n{itype} "{user_input}" için recursive OSINT başlatılıyor...')
    print('Derinlik: 3, Scraper: {"Aktif" if scraper_available else "Devre Dışı"}')
    print('-' * 50)
    
    engine.run(user_input, itype)

    print('\n' + '=' * 50)
    print('İşlem tamamlandı!')
    print(f'Sonuçlar: {DATA_DIR}/session.json dosyasında')
    
    summary = engine.store.summary()
    print(f'\n📊 ÖZET:')
    print(f'• {summary["node_count"]} düğüm')
    print(f'• {summary["edge_count"]} bağlantı') 
    print(f'• {summary["seen_count"]} işlenmiş öğe')
    
    if scraper_available:
        print('\n💡 İPUCU: "scraper" yazarak ek URL\'leri scrape edebilirsiniz')
    else:
        print('\n💡 İPUCU: Web scraping\'i etkinleştirmek için: pip install requests beautifulsoup4')