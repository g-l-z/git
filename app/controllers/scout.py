# -*- coding: utf-8 -*-
import tornado.web
import json
import re
from app.models.scout import ScoutRepository
from app.models.data_warehouse import DataWarehouseRepository
from app.controllers.base import BaseHandler

class ScoutHandler(BaseHandler):
    """瞭望管理控制器"""
    
    @tornado.web.authenticated
    def get(self):
        """显示瞭望采集页面"""
        sources = ScoutRepository.get_all_sources()
        self.render("scout_list.html", 
                   title="瞭望采集",
                   username=self.current_user,
                   sources=sources)
    
    @tornado.web.authenticated
    def post(self):
        """处理采集请求"""
        action = self.get_argument('action', '')
        
        if action == 'crawl':
            self._handle_crawl()
        elif action == 'save_selected':
            self._handle_save_selected()
        else:
            self.write({'code': -1, 'msg': '未知操作'})
    
    def _handle_crawl(self):
        """处理采集请求"""
        try:
            keyword = self.get_argument('keyword', '')
            source_ids = self.get_argument('sources', '')
            page_count = int(self.get_argument('page_count', 1))
            page_size = int(self.get_argument('page_size', 10))
            
            if not keyword:
                self.write({'code': -1, 'msg': '请输入关键词'})
                return
            
            source_list = [int(s) for s in source_ids.split(',')] if source_ids else []
            if not source_list:
                self.write({'code': -1, 'msg': '请选择采集源'})
                return
            
            results = []
            for source_id in source_list:
                source = ScoutRepository.get_source_by_id(source_id)
                if source and source['enabled'] == 1:
                    crawl_results = self._crawl_source(source, keyword, page_count, page_size)
                    results.extend(crawl_results)
            
            self.write({'code': 0, 'msg': '采集完成', 'data': results})
        except Exception as e:
            self.write({'code': -1, 'msg': f'采集失败: {str(e)}'})
    
    def _crawl_source(self, source, keyword, page_count, page_size):
        """采集单个数据源"""
        import httpx
        from bs4 import BeautifulSoup
        
        results = []
        base_url = source['base_url']
        page_url = source['page_url']
        page_step = source['page_step']
        
        try:
            headers = json.loads(source['request_headers']) if source['request_headers'] else {}
            
            # 移除Accept-Encoding，让httpx自动处理压缩
            if 'Accept-Encoding' in headers:
                del headers['Accept-Encoding']
            
            for page in range(page_count):
                pn = page * page_step
                url = page_url.format(keyword=keyword, page=pn)
                
                try:
                    response = httpx.get(url, headers=headers, timeout=30)
                    # httpx会自动处理压缩，不需要手动设置encoding
                    
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # 解析百度新闻搜索结果
                    news_items = soup.find_all('div', class_='result-op c-container xpath-log new-pmd')
                    
                    for item in news_items[:page_size]:
                        title_tag = item.find('h3', class_='news-title_1YtI1')
                        title = title_tag.get_text(strip=True) if title_tag else ''
                        
                        url_tag = item.find('a', href=True)
                        news_url = url_tag['href'] if url_tag else ''
                        
                        summary_tag = item.find('p', class_='news-summary_1YtI1')
                        summary = summary_tag.get_text(strip=True) if summary_tag else ''
                        
                        author_tag = item.find('span', class_='c-color-gray')
                        author = author_tag.get_text(strip=True) if author_tag else ''
                        
                        time_tag = item.find('span', class_='c-color-gray2')
                        publish_time = time_tag.get_text(strip=True) if time_tag else ''
                        
                        if title and news_url:
                            results.append({
                                'source_id': source['id'],
                                'source_name': source['name'],
                                'title': title,
                                'url': news_url,
                                'summary': summary,
                                'author': author,
                                'publish_time': publish_time,
                                'keywords': keyword
                            })
                    
                    if len(news_items) < page_size:
                        break
                        
                except Exception as e:
                    print(f"采集页面 {page} 失败: {e}")
                    continue
            
            return results
        except Exception as e:
            print(f"采集数据源失败: {e}")
            return results
    
    def _handle_save_selected(self):
        """保存选中的采集结果"""
        try:
            items = self.get_argument('items', '')
            if not items:
                self.write({'code': -1, 'msg': '请选择要保存的内容'})
                return
            
            items_data = json.loads(items)
            saved_count = 0
            skipped_count = 0
            
            for item in items_data:
                if not DataWarehouseRepository.exists_url(item['url']):
                    DataWarehouseRepository.create_item(
                        source_id=item['source_id'],
                        source_name=item['source_name'],
                        title=item['title'],
                        url=item['url'],
                        summary=item.get('summary'),
                        author=item.get('author'),
                        publish_time=item.get('publish_time'),
                        keywords=item.get('keywords')
                    )
                    saved_count += 1
                else:
                    skipped_count += 1
            
            self.write({'code': 0, 'msg': f'保存完成，新增 {saved_count} 条，跳过 {skipped_count} 条重复数据'})
        except Exception as e:
            self.write({'code': -1, 'msg': f'保存失败: {str(e)}'})

class DataWarehouseHandler(BaseHandler):
    """数据仓库控制器"""
    
    def get(self):
        """显示数据仓库页面或返回JSON数据"""
        page = int(self.get_argument('page', 1))
        keyword = self.get_argument('keyword', '')
        ajax = self.get_argument('ajax', 'false')
        
        # 检查是否是AJAX请求（通过X-Requested-With头或ajax参数）
        is_ajax = ajax == 'true' or self.request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        
        if keyword:
            result = DataWarehouseRepository.get_items_by_keyword(keyword, page, 20)
        else:
            result = DataWarehouseRepository.get_all_items(page, 20)
        
        if is_ajax:
            # AJAX请求，返回JSON
            self.write({'code': 0, **result})
        else:
            # 初始页面请求，渲染模板
            self.render("data_warehouse_list.html",
                       title="数据仓库",
                       username=self.current_user,
                       items=result['data'],
                       total=result['total'],
                       page=result['page'],
                       page_size=result['page_size'],
                       keyword=keyword)
    
    def post(self):
        """处理数据仓库操作"""
        action = self.get_argument('action', '')
        
        if action == 'delete':
            self._handle_delete()
        elif action == 'batch_delete':
            self._handle_batch_delete()
        else:
            self.write({'code': -1, 'msg': '未知操作'})
    
    def _handle_delete(self):
        """删除单条数据"""
        try:
            item_id = int(self.get_argument('id', 0))
            if DataWarehouseRepository.delete_item(item_id):
                self.write({'code': 0, 'msg': '删除成功'})
            else:
                self.write({'code': -1, 'msg': '删除失败'})
        except Exception as e:
            self.write({'code': -1, 'msg': f'删除失败: {str(e)}'})
    
    def _handle_batch_delete(self):
        """批量删除数据"""
        try:
            ids = self.get_argument('ids', '')
            if not ids:
                self.write({'code': -1, 'msg': '请选择要删除的内容'})
                return
            
            id_list = [int(i) for i in ids.split(',')]
            if DataWarehouseRepository.batch_delete(id_list):
                self.write({'code': 0, 'msg': '批量删除成功'})
            else:
                self.write({'code': -1, 'msg': '批量删除失败'})
        except Exception as e:
            self.write({'code': -1, 'msg': f'批量删除失败: {str(e)}'})

class ScoutSourceHandler(BaseHandler):
    """瞭望源管理控制器"""
    @tornado.web.authenticated
    def get(self):
        """显示瞭望源列表页面"""
        sources = ScoutRepository.get_all_sources()
        accept = self.request.headers.get("Accept", "")
        if "text/html" not in accept:
            self.write({'code': 0, 'data': sources})
            return
        import json
        self.render("scout_source_list.html",
                   title="深度采集 - 数据源管理",
                   username=self.current_user,
                   sources=sources,
                   sources_json=json.dumps(sources, ensure_ascii=False))

    @tornado.web.authenticated
    def post(self):
        """处理瞭望源操作"""
        action = self.get_argument('action', '')
        
        if action == 'add':
            self._handle_add()
        elif action == 'edit':
            self._handle_edit()
        elif action == 'delete':
            self._handle_delete()
        else:
            self.write({'code': -1, 'msg': '未知操作'})
    
    def _handle_add(self):
        """添加瞭望源"""
        try:
            name = self.get_argument('name', '')
            code = self.get_argument('code', '')
            base_url = self.get_argument('base_url', '')
            page_url = self.get_argument('page_url', '')
            page_step = int(self.get_argument('page_step', 10))
            request_headers = self.get_argument('request_headers', '')
            
            if not name or not code or not base_url or not page_url:
                self.write({'code': -1, 'msg': '请填写完整信息'})
                return
            
            if ScoutRepository.create_source(name, code, base_url, page_url, page_step, request_headers):
                self.write({'code': 0, 'msg': '添加成功'})
            else:
                self.write({'code': -1, 'msg': '添加失败，代码可能已存在'})
        except Exception as e:
            self.write({'code': -1, 'msg': f'添加失败: {str(e)}'})
    
    def _handle_edit(self):
        """编辑瞭望源"""
        try:
            source_id = int(self.get_argument('id', 0))
            name = self.get_argument('name', '')
            code = self.get_argument('code', '')
            base_url = self.get_argument('base_url', '')
            page_url = self.get_argument('page_url', '')
            page_step = int(self.get_argument('page_step', 10))
            enabled = int(self.get_argument('enabled', 1))
            request_headers = self.get_argument('request_headers', '')
            
            if ScoutRepository.update_source(
                source_id, name, code, base_url, page_url, page_step, request_headers, enabled
            ):
                self.write({'code': 0, 'msg': '更新成功'})
            else:
                self.write({'code': -1, 'msg': '更新失败'})
        except Exception as e:
            self.write({'code': -1, 'msg': f'更新失败: {str(e)}'})
    
    def _handle_delete(self):
        """删除瞭望源"""
        try:
            source_id = int(self.get_argument('id', 0))
            if ScoutRepository.delete_source(source_id):
                self.write({'code': 0, 'msg': '删除成功'})
            else:
                self.write({'code': -1, 'msg': '删除失败'})
        except Exception as e:
            self.write({'code': -1, 'msg': f'删除失败: {str(e)}'})


