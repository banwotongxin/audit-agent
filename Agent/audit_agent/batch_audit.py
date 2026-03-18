"""
异步批量审核管理器

支持异步并发审核多个商户，大幅提升批量审核效率。
"""

import asyncio
from typing import List, Dict, Any
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime


class BatchAuditManager:
    """
    批量审核管理器
    
    使用异步并发执行批量审核任务，提升审核吞吐量。
    """
    
    def __init__(
        self,
        agent,
        max_concurrent: int = 5,
        batch_size: int = 10
    ):
        """
        初始化批量审核管理器
        
        Args:
            agent: 审核Agent实例
            max_concurrent: 最大并发数
            batch_size: 批次大小
        """
        self.agent = agent
        self.max_concurrent = max_concurrent
        self.batch_size = batch_size
    
    async def audit_batch_async(
        self,
        merchant_ids: List[str],
        progress_callback: callable = None
    ) -> Dict[str, Any]:
        """
        异步批量审核
        
        Args:
            merchant_ids: 商户ID列表
            progress_callback: 进度回调函数
            
        Returns:
            批量审核结果
        """
        print(f"\n{'='*60}")
        print(f"批量审核开始")
        print(f"{'='*60}")
        print(f"总商户数: {len(merchant_ids)}")
        print(f"并发数: {self.max_concurrent}")
        print(f"批次大小: {self.batch_size}")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")
        
        start_time = datetime.now()
        
        # 分批处理
        batches = [
            merchant_ids[i:i + self.batch_size]
            for i in range(0, len(merchant_ids), self.batch_size)
        ]
        
        print(f"分为 {len(batches)} 个批次处理\n")
        
        all_results = []
        
        for batch_idx, batch in enumerate(batches, 1):
            print(f"\n--- 处理批次 {batch_idx}/{len(batches)} ---")
            print(f"批次大小: {len(batch)}")
            
            # 并发执行批次
            batch_results = await self._process_batch_async(batch, batch_idx, len(batches))
            all_results.extend(batch_results)
            
            # 进度回调
            if progress_callback:
                progress_callback(
                    completed=len(all_results),
                    total=len(merchant_ids),
                    batch_idx=batch_idx,
                    total_batches=len(batches)
                )
            
            print(f"批次 {batch_idx} 完成，进度: {len(all_results)}/{len(merchant_ids)}")
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # 生成汇总报告
        summary = self._generate_summary(all_results)
        
        print(f"\n{'='*60}")
        print(f"批量审核完成")
        print(f"{'='*60}")
        print(f"结束时间: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"总耗时: {duration:.2f} 秒")
        print(f"平均每商户: {duration/len(merchant_ids):.2f} 秒")
        print(f"吞吐量: {len(merchant_ids)/duration:.2f} 商户/秒")
        print(f"\n结果汇总:")
        print(f"  - 总计: {summary['total']}")
        print(f"  - 成功: {summary['success']}")
        print(f"  - 失败: {summary['error']}")
        print(f"  - 通过: {summary['passed']}")
        print(f"  - 不通过: {summary['failed']}")
        print(f"  - 需补充: {summary['need_supplement']}")
        print(f"{'='*60}\n")
        
        return {
            'total': len(merchant_ids),
            'results': all_results,
            'summary': summary,
            'duration': duration,
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'throughput': len(merchant_ids) / duration
        }
    
    async def _process_batch_async(
        self,
        merchant_ids: List[str],
        batch_idx: int,
        total_batches: int
    ) -> List[Dict[str, Any]]:
        """
        处理单个批次
        
        Args:
            merchant_ids: 商户ID列表
            batch_idx: 批次索引
            total_batches: 总批次数
            
        Returns:
            批次结果列表
        """
        loop = asyncio.get_event_loop()
        
        with ThreadPoolExecutor(max_workers=self.max_concurrent) as executor:
            # 创建异步任务
            tasks = [
                loop.run_in_executor(
                    executor,
                    self._audit_single_merchant,
                    merchant_id
                )
                for merchant_id in merchant_ids
            ]
            
            # 等待所有任务完成
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 处理结果
            processed_results = []
            for merchant_id, result in zip(merchant_ids, results):
                if isinstance(result, Exception):
                    print(f"  [错误] {merchant_id}: {str(result)}")
                    processed_results.append({
                        'merchant_id': merchant_id,
                        'status': 'error',
                        'error': str(result),
                        'report': None
                    })
                else:
                    print(f"  [完成] {merchant_id}: {result.get('overall_result', '未知')}")
                    processed_results.append({
                        'merchant_id': merchant_id,
                        'status': 'success',
                        'error': None,
                        'report': result
                    })
            
            return processed_results
    
    def _audit_single_merchant(self, merchant_id: str) -> Dict[str, Any]:
        """
        审核单个商户
        
        Args:
            merchant_id: 商户ID
            
        Returns:
            审核报告
        """
        return self.agent.audit(merchant_id)
    
    def _generate_summary(self, results: List[Dict]) -> Dict[str, int]:
        """
        生成汇总统计
        
        Args:
            results: 结果列表
            
        Returns:
            汇总统计字典
        """
        summary = {
            'total': len(results),
            'success': 0,
            'error': 0,
            'passed': 0,
            'failed': 0,
            'need_supplement': 0
        }
        
        for result in results:
            if result['status'] == 'success':
                summary['success'] += 1
                
                report = result.get('report', {})
                overall = report.get('overall_result', '')
                
                if overall == '通过':
                    summary['passed'] += 1
                elif overall == '不通过':
                    summary['failed'] += 1
                elif overall == '需补充材料':
                    summary['need_supplement'] += 1
            else:
                summary['error'] += 1
        
        return summary


def audit_batch_sync(
    agent,
    merchant_ids: List[str],
    max_concurrent: int = 5,
    batch_size: int = 10
) -> Dict[str, Any]:
    """
    同步批量审核（简化接口）
    
    Args:
        agent: 审核Agent实例
        merchant_ids: 商户ID列表
        max_concurrent: 最大并发数
        batch_size: 批次大小
        
    Returns:
        批量审核结果
    """
    manager = BatchAuditManager(agent, max_concurrent, batch_size)
    
    # 运行异步任务
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        result = loop.run_until_complete(manager.audit_batch_async(merchant_ids))
        return result
    finally:
        loop.close()


# 使用示例
async def batch_audit_example():
    """
    批量审核示例
    """
    from .agent_langgraph import AuditAgent
    
    # 创建Agent
    agent = AuditAgent(agent_id="batch_audit_agent")
    
    # 创建批量审核管理器
    manager = BatchAuditManager(agent, max_concurrent=5, batch_size=10)
    
    # 准备商户ID列表
    merchant_ids = [f"M{i:05d}" for i in range(1, 101)]
    
    # 执行批量审核
    results = await manager.audit_batch_async(
        merchant_ids,
        progress_callback=lambda completed, total, batch_idx, total_batches: 
            print(f"进度: {completed}/{total} ({completed/total*100:.1f}%)")
    )
    
    # 输出结果
    print(f"\n总审核数: {results['total']}")
    print(f"成功: {results['summary']['success']}")
    print(f"通过: {results['summary']['passed']}")
    print(f"耗时: {results['duration']:.2f} 秒")
    print(f"吞吐量: {results['throughput']:.2f} 商户/秒")


if __name__ == "__main__":
    # 运行示例
    asyncio.run(batch_audit_example())
