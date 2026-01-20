"""
URL 提取器实现 - 使用 Selenium
"""
from typing import List, Dict
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

from .interfaces import IUrlExtractor, ILogger
from .config import ChromeDriverConfig
from .models import ApiUrl


class SeleniumUrlExtractor(IUrlExtractor):
    """使用 Selenium 提取 URL"""
    
    def __init__(self, config: ChromeDriverConfig, logger: ILogger):
        self.config = config
        self.logger = logger
        self.driver = None
    
    def _setup_driver(self) -> webdriver.Chrome:
        """设置 Chrome 驱动"""
        self.logger.info("正在初始化浏览器...")
        
        options = Options()
        if self.config.headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        
        # 禁用 GCM (Google Cloud Messaging) 相关功能，避免认证错误日志
        options.add_argument('--disable-features=GCM')
        options.add_argument('--disable-background-networking')
        options.add_argument('--disable-sync')
        
        # 禁用其他不必要的功能
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-default-apps')
        
        # 设置日志级别，减少噪音
        options.add_argument('--log-level=3')  # 只显示致命错误
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        
        # 优先级：本地配置 > drivers 目录 > webdriver-manager
        local_driver = Path(self.config.local_driver_path)
        drivers_dir = Path("drivers/chromedriver-win64/chromedriver.exe")
        
        if local_driver.exists():
            self.logger.info(f"使用本地 ChromeDriver: {local_driver.absolute()}")
            service = Service(str(local_driver.absolute()))
        elif drivers_dir.exists():
            self.logger.info(f"使用 drivers 目录中的 ChromeDriver: {drivers_dir.absolute()}")
            service = Service(str(drivers_dir.absolute()))
        else:
            self.logger.info("使用 webdriver-manager 自动下载...")
            try:
                service = Service(ChromeDriverManager().install())
            except Exception as e:
                self.logger.error(f"webdriver-manager 下载失败: {e}")
                self.logger.error("请手动下载 ChromeDriver 并放置到以下位置之一：")
                self.logger.error(f"  1. {local_driver.absolute()}")
                self.logger.error(f"  2. {drivers_dir.absolute()}")
                raise Exception("ChromeDriver 初始化失败")
        
        driver = webdriver.Chrome(service=service, options=options)
        driver.implicitly_wait(self.config.implicit_wait)
        driver.set_page_load_timeout(self.config.page_load_timeout)
        
        return driver
    
    def extract_urls(self, source_url: str) -> List[Dict[str, str]]:
        """提取接口 URL 列表"""
        try:
            self.driver = self._setup_driver()
            
            self.logger.info(f"正在访问: {source_url}")
            self.driver.get(source_url)
            
            # 等待页面加载 - 增加等待时间，因为是 React 应用
            self.logger.info("等待页面加载...")
            wait = WebDriverWait(self.driver, 30)
            
            # 尝试多种选择器，因为页面结构可能变化
            selectors_to_try = [
                (By.CLASS_NAME, "g-sidebar-menu"),
                (By.CSS_SELECTOR, "[class*='sidebar']"),
                (By.CSS_SELECTOR, "a[href*='/api-']"),
            ]
            
            menu_loaded = False
            for by, selector in selectors_to_try:
                try:
                    wait.until(EC.presence_of_element_located((by, selector)))
                    self.logger.info(f"使用选择器找到元素: {selector}")
                    menu_loaded = True
                    break
                except:
                    continue
            
            if not menu_loaded:
                self.logger.warning("未找到菜单元素，尝试继续...")
            
            # 额外等待，确保 JavaScript 渲染完成
            import time
            time.sleep(3)
            
            self.logger.info("页面加载完成，开始提取接口链接...")
            
            # 尝试多种选择器提取链接
            api_urls = []
            
            # 方法1：使用原始选择器
            menu_items = self.driver.find_elements(By.CSS_SELECTOR, ".g-sidebar-menu-item a")
            
            # 方法2：如果方法1失败，尝试直接查找所有包含 /api- 的链接
            if len(menu_items) == 0:
                self.logger.info("原始选择器未找到元素，尝试备用选择器...")
                menu_items = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/api-']")
            
            self.logger.info(f"找到 {len(menu_items)} 个菜单项")
            
            # 提取标签信息
            current_tags = ""
            
            for item in menu_items:
                try:
                    href = item.get_attribute('href')
                    title = item.text.strip()
                    
                    # 清理标题：移除换行符，将多个空格替换为单个空格
                    title = ' '.join(title.split())
                    
                    # 检查是否是分类标题
                    parent = item.find_element(By.XPATH, "..")
                    parent_class = parent.get_attribute('class') or ""
                    
                    if 'category' in parent_class.lower():
                        current_tags = title
                        continue
                    
                    # 只处理 API 链接
                    if href and '/api-' in href:
                        # 如果标题为空，使用 API ID 作为临时标题
                        if not title:
                            api_id = href.split('/api-')[-1]
                            title = f"API-{api_id}"
                            self.logger.debug(f"标题为空，使用 API ID: {title}")
                        
                        api_url = ApiUrl(
                            tags=current_tags,
                            title=title,
                            url=href
                        )
                        api_urls.append(api_url.to_dict())
                        
                except Exception as e:
                    self.logger.debug(f"提取链接失败: {e}")
                    continue
            
            # 去重
            unique_urls = []
            seen = set()
            for url_info in api_urls:
                url = url_info['url']
                if url not in seen:
                    unique_urls.append(url_info)
                    seen.add(url)
            
            self.logger.info(f"成功提取 {len(unique_urls)} 个接口 URL")
            
            return unique_urls
            
        except Exception as e:
            self.logger.error(f"提取 URL 失败: {e}", exc_info=True)
            raise
        
        finally:
            if self.driver:
                self.driver.quit()
                self.logger.info("浏览器已关闭")
