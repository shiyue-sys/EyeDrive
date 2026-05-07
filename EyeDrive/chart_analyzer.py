#!/usr/bin/env python3
# 图表分析模块 - 用于分析驾驶员分心行为数据
# AI辅助生成：DeepSeek-R1-0528, 2026-03-29

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
from datetime import datetime
import numpy as np
import os
import sys

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False

class ChartAnalyzer:
    """图表分析器 - 用于分析驾驶员行为数据"""
    
    def __init__(self, csv_file):
        """初始化分析器"""
        self.csv_file = csv_file
        self.df = None
        self.load_data()
        
    def load_data(self):
        """加载CSV数据"""
        try:
            self.df = pd.read_csv(self.csv_file)
            print(f"✅ 成功加载数据: {self.csv_file}")
            print(f"📊 数据形状: {self.df.shape}")
            print(f"📋 数据列: {list(self.df.columns)}")
            
            # 转换时间戳为datetime对象
            if 'timestamp' in self.df.columns:
                self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
                self.df['time_minutes'] = (self.df['timestamp'] - self.df['timestamp'].min()).dt.total_seconds() / 60
                
        except Exception as e:
            print(f"❌ 加载数据失败: {e}")
            raise
            
    def analyze_distraction_timeline(self, output_file=None):
        """分析分心行为时间线"""
        if self.df is None or self.df.empty:
            print("❌ 没有数据可分析")
            return
            
        # 创建图表
        fig, axes = plt.subplots(3, 1, figsize=(14, 10))
        fig.suptitle('驾驶员分心行为时间线分析', fontsize=16, fontweight='bold')
        
        # 1. 分心状态时间线
        ax1 = axes[0]
        if 'distraction_status' in self.df.columns:
            # 将分心状态转换为数值（正常=0，警告=1）
            distraction_numeric = self.df['distraction_status'].apply(lambda x: 1 if x == '警告' else 0)
            ax1.plot(self.df['time_minutes'], distraction_numeric, 'r-', linewidth=2, label='分心状态')
            ax1.fill_between(self.df['time_minutes'], 0, distraction_numeric, 
                           where=(distraction_numeric == 1), color='red', alpha=0.3, label='分心时段')
            ax1.set_ylabel('分心状态\n(0=正常, 1=警告)', fontsize=10)
            ax1.set_ylim(-0.1, 1.1)
            ax1.set_yticks([0, 1])
            ax1.set_yticklabels(['正常', '警告'])
            ax1.legend(loc='upper right')
            ax1.grid(True, alpha=0.3)
            
            # 计算分心时间比例
            distraction_time = (distraction_numeric.sum() / len(distraction_numeric)) * 100
            ax1.text(0.02, 0.95, f'分心时间比例: {distraction_time:.1f}%', 
                    transform=ax1.transAxes, fontsize=10, 
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # 2. 分心行为详情 + 点头统计
        ax2 = axes[1]
        if 'distraction_details' in self.df.columns:
            # 统计各种分心行为
            distraction_types = ['手机', '抽烟', '喝水']
            distraction_counts = {}
            
            for dist_type in distraction_types:
                count = self.df['distraction_details'].str.contains(dist_type).sum()
                distraction_counts[dist_type] = count
            
            # 如果有点头数据，添加到统计中
            if 'nod_count' in self.df.columns and len(self.df) > 0:
                total_nods = self.df['nod_count'].iloc[-1]
                if total_nods > 0:
                    distraction_counts['点头'] = total_nods
                
            # 绘制柱状图
            colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FF9800']
            bars = ax2.bar(distraction_counts.keys(), distraction_counts.values(), 
                          color=colors[:len(distraction_counts)])
            ax2.set_ylabel('出现次数', fontsize=10)
            ax2.set_title('分心行为类型统计（含点头打瞌睡）', fontsize=12)
            ax2.grid(True, alpha=0.3, axis='y')
            
            # 在柱子上添加数值
            for bar in bars:
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{int(height)}', ha='center', va='bottom', fontsize=9)
        
        # 3. 疲劳状态时间线
        ax3 = axes[2]
        if 'fatigue_level' in self.df.columns:
            # 将疲劳状态转换为数值（清醒=0，疲劳=1）
            fatigue_numeric = self.df['fatigue_level'].apply(lambda x: 1 if x == '疲劳' else 0)
            ax3.plot(self.df['time_minutes'], fatigue_numeric, 'b-', linewidth=2, label='疲劳状态')
            ax3.fill_between(self.df['time_minutes'], 0, fatigue_numeric, 
                           where=(fatigue_numeric == 1), color='blue', alpha=0.3, label='疲劳时段')
            ax3.set_xlabel('时间 (分钟)', fontsize=10)
            ax3.set_ylabel('疲劳状态\n(0=清醒, 1=疲劳)', fontsize=10)
            ax3.set_ylim(-0.1, 1.1)
            ax3.set_yticks([0, 1])
            ax3.set_yticklabels(['清醒', '疲劳'])
            ax3.legend(loc='upper right')
            ax3.grid(True, alpha=0.3)
            
            # 计算疲劳时间比例
            fatigue_time = (fatigue_numeric.sum() / len(fatigue_numeric)) * 100
            ax3.text(0.02, 0.95, f'疲劳时间比例: {fatigue_time:.1f}%', 
                    transform=ax3.transAxes, fontsize=10, 
                    bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5))
        
        plt.tight_layout()
        
        # 保存图表
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"📈 图表已保存: {output_file}")
        
        plt.show()
        
    def analyze_behavior_patterns(self, output_file=None):
        """分析行为模式"""
        if self.df is None or self.df.empty:
            print("❌ 没有数据可分析")
            return
            
        # 创建图表
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('驾驶员行为模式分析', fontsize=16, fontweight='bold')
        
        # 1. 眼睛开合度变化
        ax1 = axes[0, 0]
        if 'eye_aspect' in self.df.columns:
            ax1.plot(self.df['time_minutes'], self.df['eye_aspect'], 'g-', linewidth=1.5, alpha=0.7)
            ax1.axhline(y=0.15, color='r', linestyle='--', alpha=0.5, label='疲劳阈值 (0.15)')
            ax1.set_xlabel('时间 (分钟)')
            ax1.set_ylabel('眼睛开合度')
            ax1.set_title('眼睛开合度变化')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            
            # 计算低于阈值的比例
            below_threshold = (self.df['eye_aspect'] < 0.15).sum() / len(self.df) * 100
            ax1.text(0.02, 0.95, f'闭眼比例: {below_threshold:.1f}%', 
                    transform=ax1.transAxes, fontsize=9, 
                    bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.5))
        
        # 2. 嘴巴开合度变化
        ax2 = axes[0, 1]
        if 'mouth_aspect' in self.df.columns:
            ax2.plot(self.df['time_minutes'], self.df['mouth_aspect'], 'orange', linewidth=1.5, alpha=0.7)
            ax2.axhline(y=0.65, color='r', linestyle='--', alpha=0.5, label='哈欠阈值 (0.65)')
            ax2.set_xlabel('时间 (分钟)')
            ax2.set_ylabel('嘴巴开合度')
            ax2.set_title('嘴巴开合度变化')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
            
            # 计算高于阈值的比例
            above_threshold = (self.df['mouth_aspect'] > 0.65).sum() / len(self.df) * 100
            ax2.text(0.02, 0.95, f'哈欠比例: {above_threshold:.1f}%', 
                    transform=ax2.transAxes, fontsize=9, 
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # 3. 眨眼和哈欠累计次数
        ax3 = axes[1, 0]
        if 'blink_count' in self.df.columns and 'yawn_count' in self.df.columns:
            ax3.plot(self.df['time_minutes'], self.df['blink_count'], 'b-', linewidth=2, label='眨眼次数')
            ax3.plot(self.df['time_minutes'], self.df['yawn_count'], 'r-', linewidth=2, label='哈欠次数')
            ax3.set_xlabel('时间 (分钟)')
            ax3.set_ylabel('累计次数')
            ax3.set_title('眨眼和哈欠累计次数')
            ax3.legend()
            ax3.grid(True, alpha=0.3)
            
            # 显示最终次数
            final_blinks = self.df['blink_count'].iloc[-1] if len(self.df) > 0 else 0
            final_yawns = self.df['yawn_count'].iloc[-1] if len(self.df) > 0 else 0
            ax3.text(0.02, 0.95, f'总眨眼: {final_blinks}\n总哈欠: {final_yawns}', 
                    transform=ax3.transAxes, fontsize=9, 
                    bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5))
        
        # 4. 行为关联分析
        ax4 = axes[1, 1]
        if 'distraction_status' in self.df.columns and 'fatigue_level' in self.df.columns:
            # 创建行为状态矩阵
            states = []
            for idx, row in self.df.iterrows():
                if row['distraction_status'] == '警告' and row['fatigue_level'] == '疲劳':
                    states.append('分心+疲劳')
                elif row['distraction_status'] == '警告':
                    states.append('仅分心')
                elif row['fatigue_level'] == '疲劳':
                    states.append('仅疲劳')
                else:
                    states.append('正常')
            
            # 统计各种状态
            state_counts = pd.Series(states).value_counts()
            
            # 绘制饼图
            colors = ['#4CAF50', '#FF9800', '#F44336', '#2196F3']
            wedges, texts, autotexts = ax4.pie(state_counts.values, labels=state_counts.index, 
                                              autopct='%1.1f%%', colors=colors, startangle=90)
            ax4.set_title('行为状态分布')
            
            # 美化文本
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontsize(9)
                autotext.set_fontweight('bold')
        
        plt.tight_layout()
        
        # 保存图表
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"📈 行为模式图表已保存: {output_file}")
        
        plt.show()
        
    def generate_summary_report(self, output_file=None):
        """生成总结报告"""
        if self.df is None or self.df.empty:
            print("❌ 没有数据可生成报告")
            return
            
        report_lines = []
        report_lines.append("=" * 60)
        report_lines.append("驾驶员行为分析报告")
        report_lines.append("=" * 60)
        report_lines.append(f"分析文件: {os.path.basename(self.csv_file)}")
        report_lines.append(f"分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"总记录数: {len(self.df)}")
        
        if 'timestamp' in self.df.columns:
            start_time = self.df['timestamp'].min()
            end_time = self.df['timestamp'].max()
            duration = (end_time - start_time).total_seconds() / 60  # 分钟
            report_lines.append(f"监测时段: {start_time.strftime('%Y-%m-%d %H:%M:%S')} - {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
            report_lines.append(f"监测时长: {duration:.1f} 分钟")
        
        # 分心行为统计
        if 'distraction_status' in self.df.columns:
            distraction_count = (self.df['distraction_status'] == '警告').sum()
            distraction_percentage = (distraction_count / len(self.df)) * 100
            report_lines.append(f"分心记录: {distraction_count} 次 ({distraction_percentage:.1f}%)")
            
            # 分心行为类型统计
            if 'distraction_details' in self.df.columns:
                distraction_types = ['手机', '抽烟', '喝水']
                for dist_type in distraction_types:
                    count = self.df['distraction_details'].str.contains(dist_type).sum()
                    if count > 0:
                        report_lines.append(f"  • {dist_type}: {count} 次")
        
        # 疲劳行为统计
        if 'fatigue_level' in self.df.columns:
            fatigue_count = (self.df['fatigue_level'] == '疲劳').sum()
            fatigue_percentage = (fatigue_count / len(self.df)) * 100
            report_lines.append(f"疲劳记录: {fatigue_count} 次 ({fatigue_percentage:.1f}%)")
        
        # 生理指标统计
        if 'eye_aspect' in self.df.columns:
            avg_eye = self.df['eye_aspect'].mean()
            min_eye = self.df['eye_aspect'].min()
            max_eye = self.df['eye_aspect'].max()
            report_lines.append(f"眼睛开合度: 平均={avg_eye:.3f}, 最小={min_eye:.3f}, 最大={max_eye:.3f}")
            
        if 'mouth_aspect' in self.df.columns:
            avg_mouth = self.df['mouth_aspect'].mean()
            min_mouth = self.df['mouth_aspect'].min()
            max_mouth = self.df['mouth_aspect'].max()
            report_lines.append(f"嘴巴开合度: 平均={avg_mouth:.3f}, 最小={min_mouth:.3f}, 最大={max_mouth:.3f}")
        
        # 眨眼和哈欠统计
        if 'blink_count' in self.df.columns and len(self.df) > 0:
            final_blinks = self.df['blink_count'].iloc[-1]
            report_lines.append(f"总眨眼次数: {final_blinks}")
            
        if 'yawn_count' in self.df.columns and len(self.df) > 0:
            final_yawns = self.df['yawn_count'].iloc[-1]
            report_lines.append(f"总哈欠次数: {final_yawns}")
        
        # 点头统计
        if 'nod_count' in self.df.columns and len(self.df) > 0:
            final_nods = self.df['nod_count'].iloc[-1]
            report_lines.append(f"总点头次数: {final_nods}")
            if final_nods > 5:
                report_lines.append("  ⚠️ 点头打瞌睡次数较多，存在严重疲劳驾驶风险！")
            elif final_nods > 2:
                report_lines.append("  ⚠️ 检测到点头打瞌睡行为，请注意休息")
        
        # 安全评估
        report_lines.append("\n安全评估:")
        distraction_risk = "低"
        if distraction_percentage > 20:
            distraction_risk = "高"
        elif distraction_percentage > 10:
            distraction_risk = "中"
            
        fatigue_risk = "低"
        if fatigue_percentage > 30:
            fatigue_risk = "高"
        elif fatigue_percentage > 15:
            fatigue_risk = "中"
            
        report_lines.append(f"• 分心风险: {distraction_risk}")
        report_lines.append(f"• 疲劳风险: {fatigue_risk}")
        
        overall_risk = "低"
        if distraction_risk == "高" or fatigue_risk == "高":
            overall_risk = "高"
        elif distraction_risk == "中" or fatigue_risk == "中":
            overall_risk = "中"
            
        report_lines.append(f"• 总体风险: {overall_risk}")
        
        # 建议
        report_lines.append("\n改进建议:")
        if distraction_percentage > 20:
            report_lines.append("• 分心行为较多，建议加强驾驶专注度训练")
        elif distraction_percentage > 10:
            report_lines.append("• 分心行为需注意控制")
        else:
            report_lines.append("• 驾驶专注度良好")
            
        if fatigue_percentage > 30:
            report_lines.append("• 疲劳程度较高，建议增加休息时间")
        elif fatigue_percentage > 15:
            report_lines.append("• 疲劳程度适中，注意适时休息")
        else:
            report_lines.append("• 疲劳控制良好，继续保持")
            
        if final_blinks > 50:
            report_lines.append("• 眨眼频繁，注意眼睛疲劳")
            
        if final_yawns > 10:
            report_lines.append("• 哈欠次数较多，可能需要休息")
            
        report_lines.append("=" * 60)
        
        # 输出报告
        report_text = "\n".join(report_lines)
        print(report_text)
        
        # 保存报告到文件
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report_text)
            print(f"📄 报告已保存: {output_file}")
            
        return report_text
        
    def export_all_analysis(self, output_dir=None):
        """导出所有分析结果"""
        if output_dir is None:
            output_dir = os.path.splitext(self.csv_file)[0] + "_analysis"
            
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成各种分析结果
        timeline_file = os.path.join(output_dir, "distraction_timeline.png")
        patterns_file = os.path.join(output_dir, "behavior_patterns.png")
        report_file = os.path.join(output_dir, "summary_report.txt")
        
        print(f"📁 分析结果将保存到: {output_dir}")
        
        try:
            self.analyze_distraction_timeline(timeline_file)
            self.analyze_behavior_patterns(patterns_file)
            self.generate_summary_report(report_file)
            
            print(f"✅ 所有分析结果已导出到: {output_dir}")
            return output_dir
            
        except Exception as e:
            print(f"❌ 分析导出失败: {e}")
            raise

def main():
    """主函数 - 用于命令行使用"""
    if len(sys.argv) < 2:
        print("使用方法: python chart_analyzer.py <csv文件> [输出目录]")
        print("示例: python chart_analyzer.py driving_report.csv")
        return
        
    csv_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not os.path.exists(csv_file):
        print(f"❌ 文件不存在: {csv_file}")
        return
        
    try:
        analyzer = ChartAnalyzer(csv_file)
        
        # 导出所有分析结果
        analyzer.export_all_analysis(output_dir)
        
        # 显示交互式图表
        print("\n📊 显示交互式图表...")
        analyzer.analyze_distraction_timeline()
        analyzer.analyze_behavior_patterns()
        
    except Exception as e:
        print(f"❌ 分析失败: {e}")

if __name__ == "__main__":
    main()
