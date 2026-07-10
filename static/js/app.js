var selectedGender = '男';

function selectGender(gender) {
    selectedGender = gender;
    document.querySelectorAll('.gender-option').forEach(function(el) {
        el.classList.remove('selected');
    });
    event.target.classList.add('selected');
}

function setCurrentDateTime() {
    var now = new Date();
    var year = now.getFullYear();
    var month = String(now.getMonth() + 1).padStart(2, '0');
    var day = String(now.getDate()).padStart(2, '0');
    var hour = String(now.getHours()).padStart(2, '0');
    var minute = String(now.getMinutes()).padStart(2, '0');
    
    document.getElementById('query_date').value = year + '-' + month + '-' + day;
    document.getElementById('query_time').value = hour + ':' + minute;
}

document.addEventListener('DOMContentLoaded', function() {
    setCurrentDateTime();
});

async function submitForm() {
    var birthYear = document.getElementById('birth_year').value;
    var birthMonth = document.getElementById('birth_month').value;
    var birthDay = document.getElementById('birth_day').value;
    var birthHour = document.getElementById('birth_hour').value;
    var birthMinute = document.getElementById('birth_minute').value;
    
    var birthDate = birthYear + '-' + (birthMonth.length === 1 ? '0' + birthMonth : birthMonth) + '-' + (birthDay.length === 1 ? '0' + birthDay : birthDay);
    var birthTime = (birthHour.length === 1 ? '0' + birthHour : birthHour) + ':' + (birthMinute.length === 1 ? '0' + birthMinute : birthMinute);
    
    var queryDate = document.getElementById('query_date').value;
    var queryTime = document.getElementById('query_time').value;
    
    var liuqinFather = document.getElementById('liuqin_father').value;
    var liuqinMother = document.getElementById('liuqin_mother').value;
    var liuqinBrother = document.getElementById('liuqin_brother').value;
    var liuqinSpouse = document.getElementById('liuqin_spouse').value;
    var liuqinChildren = document.getElementById('liuqin_children').value;
    
    var knownShengxiao = {};
    if (liuqinFather) knownShengxiao['父亲'] = liuqinFather;
    if (liuqinMother) knownShengxiao['母亲'] = liuqinMother;
    if (liuqinBrother) knownShengxiao['兄弟'] = liuqinBrother;
    if (liuqinSpouse) knownShengxiao['配偶'] = liuqinSpouse;
    if (liuqinChildren) knownShengxiao['子女'] = liuqinChildren;
    
    if (!birthYear || !birthMonth || !birthDay || !birthHour || !birthMinute || !queryDate || !queryTime) {
        alert('请填写完整信息');
        return;
    }
    
    document.getElementById('basic_result').innerHTML = '<div class="loading">计算中...</div>';
    document.getElementById('destiny_result').innerHTML = '<div class="loading">计算中...</div>';
    document.getElementById('keke_result').innerHTML = '<div class="loading">计算中...</div>';
    document.getElementById('liunian_result').innerHTML = '<div class="loading">计算中...</div>';
    
    try {
        var response = await fetch('/api/calculate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                gender: selectedGender,
                birth_date: birthDate,
                birth_time: birthTime,
                query_date: queryDate,
                query_time: queryTime,
                known_shengxiao: knownShengxiao
            })
        });
        
        var data = await response.json();
        
        document.getElementById('basic_result').innerHTML = data.basic;
        document.getElementById('destiny_result').innerHTML = data.destiny;
        document.getElementById('keke_result').innerHTML = data.keke || '';
        document.getElementById('liunian_result').innerHTML = data.liunian;
    } catch (error) {
        document.getElementById('basic_result').innerHTML = '<div class="result-card error-card"><div class="card-title">错误</div><pre>' + error.message + '</pre></div>';
        document.getElementById('destiny_result').innerHTML = '';
        document.getElementById('keke_result').innerHTML = '';
        document.getElementById('liunian_result').innerHTML = '';
    }
}