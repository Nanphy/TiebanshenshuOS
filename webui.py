import datetime
from flask import Flask, request, jsonify, render_template
from main import TieBanCalculator, convert_to_bazi_info

calculator = None

def init_calculator():
    global calculator
    if calculator is None:
        calculator = TieBanCalculator()
    return calculator

def format_bazi(bazi):
    return f"{bazi['year']} {bazi['month']} {bazi['day']} {bazi['time']}"

def generate_report(gender, birth_date_str, birth_time_str, query_date_str, query_time_str, known_shengxiao=None):
    try:
        calc = init_calculator()
        
        birth_date = datetime.datetime.strptime(birth_date_str, "%Y-%m-%d").date()
        birth_time = datetime.datetime.strptime(birth_time_str, "%H:%M").time()
        birth_datetime = datetime.datetime.combine(birth_date, birth_time)
        
        query_date = datetime.datetime.strptime(query_date_str, "%Y-%m-%d").date()
        query_time = datetime.datetime.strptime(query_time_str, "%H:%M").time()
        query_datetime = datetime.datetime.combine(query_date, query_time)
        
        if birth_datetime.hour >= 23:
            birth_datetime = birth_datetime + datetime.timedelta(days=1)
            birth_datetime = birth_datetime.replace(hour=0)
        
        info_b = convert_to_bazi_info(birth_datetime)
        info_q = convert_to_bazi_info(query_datetime)
        
        if not info_b or not info_q:
            return error_html("八字转换失败，请检查输入的日期时间是否正确。"), "", "", ""
        
        payload = {
            "birth_info": info_b,
            "query_info": info_q,
            "gender": gender
        }
        if known_shengxiao:
            payload["known_shengxiao"] = known_shengxiao
        
        result = calc.calculate(payload)
        
        basic_html = f"""
<div class="result-grid">
    <div class="result-card">
        <div class="card-title">基本信息</div>
        <div class="info-item"><span class="info-label">性别</span><span class="info-value">{gender}</span></div>
        <div class="info-item"><span class="info-label">农历生日</span><span class="info-value">{info_b['lunar_str']}</span></div>
        <div class="info-item"><span class="info-label">闰月</span><span class="info-value">{['否', '是'][info_b['is_leap']]}</span></div>
    </div>
    <div class="result-card">
        <div class="card-title">八字信息</div>
        <div class="info-item"><span class="info-label">出生八字</span><span class="info-value bazi">{format_bazi(info_b['bazi'])}</span></div>
        <div class="info-item"><span class="info-label">求测日期</span><span class="info-value">{info_q['date_str']}</span></div>
        <div class="info-item"><span class="info-label">求测八字</span><span class="info-value bazi">{format_bazi(info_q['bazi'])}</span></div>
    </div>
    <div class="result-card">
        <div class="card-title">基础命数</div>
        <div class="info-item"><span class="info-label">先天命数</span><span class="info-value highlight">{result['cong_num']}</span></div>
        <div class="info-item"><span class="info-label">五音命数</span><span class="info-value">{result['tone_num']}</span></div>
        <div class="info-item"><span class="info-label">本命数</span><span class="info-value highlight">{result['main_num']}</span></div>
        <div class="info-item"><span class="info-label">后天命数</span><span class="info-value">{result['pn_num']}</span></div>
    </div>
    <div class="result-card">
        <div class="card-title">卦象信息</div>
        <div class="info-item"><span class="info-label">考刻结果</span><span class="info-value">{result['moment_calc'].split('(')[0].strip()}</span></div>
        <div class="info-item"><span class="info-label">十二辟卦</span><span class="info-value highlight">{result['hex_name']}</span></div>
        <div class="info-item"><span class="info-label">日命数与运数</span><span class="info-value">{result['day_life_calc']}</span></div>
    </div>
</div>
"""
        
        destiny_html = ""
        if result['tbl_data']:
            tbl = result['tbl_data']
            base, seq, offsets = tbl['base'], tbl['seq'], tbl['offsets']
            destiny_html = f"""
<div class="result-card destiny-card">
    <div class="card-title">{result['moment_cn']}生人 - 先天命数 {result['cong_num']} - {result['hex_name']}(+{base})</div>
    <div class="info-item"><span class="info-label">序数</span><span class="info-value">{seq}</span></div>
</div>
<div class="table-wrapper">
<table class="data-table">
    <colgroup>
        <col style="width: 20%;">
        <col style="width: 15%;">
        <col style="width: 65%;">
    </colgroup>
    <thead>
        <tr><th>卦象</th><th>先天命数</th><th>卦象详情</th></tr>
    </thead>
    <tbody>
"""
            for item, values in offsets.items():
                for val in values:
                    total = base + seq + val
                    duanyu, duanyu_age = calc.get_fortune_duanyu(total)
                    if not duanyu:
                        duanyu = "未找到断语"
                    destiny_html += f"<tr><td>{item}</td><td>{total}</td><td class='duanyu'>{duanyu}</td></tr>"
            destiny_html += "</tbody></table></div>"
        else:
            destiny_html = """
<div class="result-card">
    <div class="card-title">未找到匹配的本命条文数据</div>
</div>
"""
        
        liunian_html = """
<div class="table-wrapper">
<table class="data-table liunian-table">
    <thead>
        <tr><th>流年</th><th>干支</th><th>四声</th><th>标记</th><th>字母</th><th>原断语</th><th>原断年龄</th><th>校正后断语</th><th>校正年龄</th></tr>
    </thead>
    <tbody>
"""
        
        for i in [item for item in result['liunian'] if 1 <= item['age'] <= 100]:
            original_duanyu = i['original_duanyu']
            corrected_duanyu = i['corrected_duanyu']
            
            liunian_html += f"""
<tr>
    <td>{i['age']}</td>
    <td>{i['year']}</td>
    <td>{i['sound']}</td>
    <td>{i['marker']}</td>
    <td>{i['letter']}</td>
    <td class="duanyu">{original_duanyu}</td>
    <td>{i['original_duanyu_age']}</td>
    <td class="duanyu">{corrected_duanyu}</td>
    <td>{i['corrected_duanyu_age']}</td>
</tr>
"""
        
        liunian_html += "</tbody></table></div>"
        
        keke_html = ""
        if result.get('keke'):
            keke = result['keke']
            keke_html = """
<div class="keke-columns">
"""
            keke_html += f"""
<div class="result-card">
    <div class="card-title">考刻定分</div>
    <div class="info-item"><span class="info-label">年元</span><span class="info-value">{keke.get('jiayun', '')}</span></div>
    <div class="info-item"><span class="info-label">日宿</span><span class="info-value">{keke.get('day_su', '')}</span></div>
    <div class="info-item"><span class="info-label">时宿</span><span class="info-value">{keke.get('hour_su', '')}</span></div>
    <div class="info-item"><span class="info-label">刻数</span><span class="info-value">第{keke.get('k_true', keke.get('k_initial', 0))}刻</span></div>
</div>
"""
            if keke.get('liuqinjishu'):
                keke_html += """
<div class="result-card">
    <div class="card-title">六亲基数</div>
"""
                for liuqin, jishu in keke['liuqinjishu'].items():
                    keke_html += f"<div class='info-item'><span class='info-label'>{liuqin}</span><span class='info-value'>{jishu}</span></div>"
                keke_html += "</div>"
            
            if keke.get('base_number'):
                bn = keke['base_number']
                keke_html += f"""
<div class="result-card">
    <div class="card-title">基础数计算(BASE)</div>
    <div class="info-item"><span class="info-label">年柱数</span><span class="info-value">{bn.get('year_num', 0)}</span></div>
    <div class="info-item"><span class="info-label">月柱数</span><span class="info-value">{bn.get('month_num', 0)}</span></div>
    <div class="info-item"><span class="info-label">日柱数</span><span class="info-value">{bn.get('day_num', 0)}</span></div>
    <div class="info-item"><span class="info-label">时柱数</span><span class="info-value">{bn.get('time_num', 0)}</span></div>
    <div class="info-item"><span class="info-label">基础数</span><span class="info-value">{bn.get('base', 0)}</span></div>
</div>
"""
            
            if keke.get('core_number'):
                keke_html += f"""
<div class="result-card">
    <div class="card-title">核心数(CORE)</div>
    <div class="info-item"><span class="info-label">核心数</span><span class="info-value">{keke['core_number']}</span></div>
</div>
"""
            
            if keke.get('huangji_total'):
                hj = keke['huangji_total']
                keke_html += f"""
<div class="result-card">
    <div class="card-title">皇极玄机总卦</div>
    <div class="info-item"><span class="info-label">总策数</span><span class="info-value">{hj.get('total', 0)}</span></div>
    <div class="info-item"><span class="info-label">皇极卦</span><span class="info-value">{hj.get('huangji_gua', '')}</span></div>
    <div class="info-item"><span class="info-label">上卦</span><span class="info-value">{hj.get('shang_gua', '')}</span></div>
    <div class="info-item"><span class="info-label">下卦</span><span class="info-value">{hj.get('xia_gua', '')}</span></div>
</div>
"""
            
            if keke.get('liuqin_shengxiao_range'):
                ls = keke['liuqin_shengxiao_range']
                keke_html += """
<div class="result-card">
    <div class="card-title">六亲生肖范围</div>
"""
                for liuqin, info in ls.items():
                    shengxiao = ",".join(info.get('shengxiao_range', []))
                    keke_html += f"<div class='info-item'><span class='info-label'>{liuqin}</span><span class='info-value'>{shengxiao}</span></div>"
                keke_html += "</div>"
            
            if keke.get('renyuan_shu'):
                ry = keke['renyuan_shu']
                keke_html += f"""
<div class="result-card">
    <div class="card-title">人元数计算</div>
    <div class="info-item"><span class="info-label">天元数</span><span class="info-value">{ry.get('tian_yuan', 0)}</span></div>
    <div class="info-item"><span class="info-label">地元数</span><span class="info-value">{ry.get('di_yuan', 0)}</span></div>
    <div class="info-item"><span class="info-label">A值</span><span class="info-value">{ry.get('A', 0)}</span></div>
    <div class="info-item"><span class="info-label">B值</span><span class="info-value">{ry.get('B', 0)}</span></div>
    <div class="info-item"><span class="info-label">人元基数</span><span class="info-value">{ry.get('ren_yuan_base', 0)}</span></div>
</div>
"""
            
            if keke.get('liuqin_ming_shu'):
                lqms = keke['liuqin_ming_shu']
                keke_html += """
<div class="result-card">
    <div class="card-title">六亲条文命数</div>
"""
                for liuqin, num in lqms.items():
                    keke_html += f"<div class='info-item'><span class='info-label'>{liuqin}</span><span class='info-value'>{num}</span></div>"
                keke_html += "</div>"
            
            if keke.get('kaoke_qushu'):
                kq = keke['kaoke_qushu']
                keke_html += f"""
<div class="result-card">
    <div class="card-title">考刻取数法(先天)</div>
    <div class="info-item"><span class="info-label">基本卦</span><span class="info-value">{kq['basic_gua']['gua_name']}</span></div>
    <div class="info-item"><span class="info-label">互卦</span><span class="info-value">{kq['hu_gua']['hu_gua_name']}</span></div>
    <div class="info-item"><span class="info-label">基本数</span><span class="info-value">{kq['basic_number']}</span></div>
    <div class="info-item"><span class="info-label">最佳数</span><span class="info-value">{kq['best_number']}</span></div>
"""
                for c in kq['candidates'][:4]:
                    keke_html += f"<div class='info-item'><span class='info-label'>{c['desc']}</span><span class='info-value'>{c['gua_name']}+{c['hu_gua_name']}={c['number']}</span></div>"
                keke_html += "</div>"
            
            if keke.get('houtian_yuncheng'):
                hy = keke['houtian_yuncheng']
                keke_html += f"""
<div class="result-card">
    <div class="card-title">后天运程取数法</div>
    <div class="info-item"><span class="info-label">基本卦</span><span class="info-value">{hy['basic_gua']}</span></div>
    <div class="info-item"><span class="info-label">互卦</span><span class="info-value">{hy['hu_gua']['hu_gua_name']}</span></div>
    <div class="info-item"><span class="info-label">基本数</span><span class="info-value">{hy['basic_number']}</span></div>
    <div class="info-item"><span class="info-label">最佳数</span><span class="info-value">{hy['best_number']}</span></div>
"""
                for j in hy['jiajian_results']:
                    keke_html += f"<div class='info-item'><span class='info-label'>加减{j['multiplier']}×48</span><span class='info-value'>+{j['add']} / -{j['sub']}</span></div>"
                keke_html += "</div>"
            
            if keke.get('tiaowen_by_topic'):
                keke_html += """
<div class="result-card">
    <div class="card-title">按事项查询条文</div>
"""
                for topic, info in keke['tiaowen_by_topic'].items():
                    keke_html += f"<div class='info-item'><span class='info-label'>{topic}</span><span class='info-value'>{info.get('duanyu', '')}</span></div>"
                keke_html += "</div>"
            
            if keke.get('kao_ke_info'):
                kao_info = keke['kao_ke_info']
                keke_html += f"""
<div class="result-card">
    <div class="card-title">考刻验证</div>
    <div class="info-item"><span class="info-label">验证六亲</span><span class="info-value">{kao_info.get('liuqin_type', '')}</span></div>
    <div class="info-item"><span class="info-label">已知生肖</span><span class="info-value">{kao_info.get('target_shengxiao', '')}</span></div>
    <div class="info-item"><span class="info-label">确认刻数</span><span class="info-value">第{keke.get('k_true', 0)}刻</span></div>
</div>
"""
            
            
            
            
            
            if keke.get('liuqin_gongwei'):
                gw = keke['liuqin_gongwei']
                
                ming_gong = gw.get('ming_gong', {})
                keke_html += f"""
<div class="result-card">
    <div class="card-title">命宫信息</div>
    <div class="info-item"><span class="info-label">命宫</span><span class="info-value">{ming_gong.get('ming_gong', '')} ({ming_gong.get('ming_gong_shengxiao', '')})</span></div>
</div>
"""
                
                yong_shen = gw.get('yong_shen', {})
                keke_html += f"""
<div class="result-card">
    <div class="card-title">用神分析</div>
    <div class="info-item"><span class="info-label">日主五行</span><span class="info-value">{yong_shen.get('day_wuxing', '')}</span></div>
    <div class="info-item"><span class="info-label">用神</span><span class="info-value">{','.join(yong_shen.get('yong_shen', []))}</span></div>
    <div class="info-item"><span class="info-label">五行分布</span><span class="info-value">木{yong_shen.get('wuxing_count', {}).get('木', 0)}火{yong_shen.get('wuxing_count', {}).get('火', 0)}土{yong_shen.get('wuxing_count', {}).get('土', 0)}金{yong_shen.get('wuxing_count', {}).get('金', 0)}水{yong_shen.get('wuxing_count', {}).get('水', 0)}</span></div>
</div>
"""
                
                shen_info = gw.get('shen_info', {})
                if shen_info.get('has_ji_shen') or shen_info.get('has_e_shen'):
                    keke_html += f"""
<div class="result-card">
    <div class="card-title">神煞信息</div>
"""
                    if shen_info.get('has_ji_shen'):
                        ji_shen_list = [shen_name for shen_name in shen_info.get('ji_shen', {}).keys()]
                        keke_html += f"<div class='info-item'><span class='info-label'>吉神</span><span class='info-value'>{','.join(ji_shen_list)}</span></div>"
                    if shen_info.get('has_e_shen'):
                        e_shen_list = [shen_name for shen_name in shen_info.get('e_shen', {}).keys()]
                        keke_html += f"<div class='info-item'><span class='info-label'>恶神</span><span class='info-value'>{','.join(e_shen_list)}</span></div>"
                    keke_html += "</div>"
            
            if keke.get('bazi_gong'):
                bg = keke['bazi_gong']
                keke_html += f"""
<div class="result-card">
    <div class="card-title">卦宫信息</div>
    <div class="info-item"><span class="info-label">日主五行</span><span class="info-value">{bg.get('day_wuxing', '')}</span></div>
    <div class="info-item"><span class="info-label">所属卦宫</span><span class="info-value">{bg.get('gong', '')}</span></div>
</div>
"""
            
            
            
            
            
            
            

            
            if keke.get('peyou_xingming'):
                px = keke['peyou_xingming']
                xing_list = px.get('xing', [])
                ming_list = px.get('ming', [])
                if xing_list or ming_list:
                    keke_html += f"""
<div class="result-card">
    <div class="card-title">铁板直断配偶姓名法</div>
"""
                    if xing_list:
                        xing_names = [x.get('xing', '') for x in xing_list]
                        keke_html += f"""
    <div class="info-item"><span class="info-label">推算姓氏</span><span class="info-value">{', '.join(xing_names)}</span></div>
"""
                    if ming_list:
                        ming_names = [m.get('ming', '') for m in ming_list]
                        keke_html += f"""
    <div class="info-item"><span class="info-label">推算名字</span><span class="info-value">{', '.join(ming_names)}</span></div>
"""
                    keke_html += "</div>"
            
            
            
            
            
            
            
            
            
            keke_html += """
</div>
"""
        
        return basic_html, destiny_html, liunian_html, keke_html
        
    except Exception as e:
        import traceback
        return error_html(f"计算出错: {str(e)}\n\n{traceback.format_exc()}"), "", "", ""

def error_html(msg):
    return f"""
<div class="result-card error-card">
    <div class="card-title">错误</div>
    <pre>{msg}</pre>
</div>
"""

app = Flask(__name__)

@app.route('/')
def index():
    today = datetime.date.today().strftime("%Y-%m-%d")
    return render_template('index.html', today=today)

@app.route('/api/calculate', methods=['POST'])
def api_calculate():
    data = request.get_json()
    known_shengxiao = data.get('known_shengxiao', None)
    basic, destiny, liunian, keke = generate_report(
        data['gender'],
        data['birth_date'],
        data['birth_time'],
        data['query_date'],
        data['query_time'],
        known_shengxiao
    )
    return jsonify({'basic': basic, 'destiny': destiny, 'liunian': liunian, 'keke': keke})

def run_flask():
    app.run(host='0.0.0.0', port=7860, debug=False)

if __name__ == "__main__":
    print("正在初始化铁板神数排盘系统...")
    init_calculator()
    print("系统初始化完成，启动 WebUI...")
    run_flask()