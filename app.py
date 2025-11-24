import streamlit as st
import pandas as pd
from datetime import datetime
import random
import plotly.express as px
import plotly.graph_objects as go

# 设置页面标题和图标
st.set_page_config(page_title="哲思记账本", page_icon="📖", layout="wide")
st.title("📖 哲思记账本")

# --- 扩展哲思文案库 ---
PHILOSOPHY_PROMPTS = {
    # 支出标签
    "生存保障": [
        "老子言‘知足者富’——满足基本需求的支出是‘生存基石’，过度追求奢华则是‘欲望的枷锁’。",
        "孔子曰‘节用而爱人’——合理规划生存支出，才能有余力关爱他人。",
        "斯多葛学派：‘控制可控之事，接纳不可控之物’——生存刚需是可控的责任，无需为多余的奢华焦虑。"
    ],
    "认知升级": [
        "亚里士多德认为‘求知是人类的本性’——这笔支出不是消费，是对‘精神自我’的投资。",
        "培根说‘知识就是力量’——投资学习，是回报率最高的选择。",
        "笛卡尔：‘我思故我在’——持续认知升级，才能让自我存在更有厚度。",
        "王阳明‘知行合一’——学习的支出，最终要落地为行动的力量。"
    ],
    "心灵滋养": [
        "尼采说‘每一个不曾起舞的日子，都是对生命的辜负’——这笔支出是你为心灵寻得的诗意。",
        "梭罗在《瓦尔登湖》中写道：‘我深入森林是因为我希望有意识地生活’——心灵需要滋养，如同身体需要食物。",
        "庄子‘乘物以游心’——适度的心灵消费，是让精神自由的途径。",
        "罗素：‘须知参差多态，乃是幸福本源’——体验不同的文化、艺术，让心灵更丰盈。"
    ],
    "即时快感": [
        "叔本华说：‘欲望是痛苦的根源’——此刻的‘想要’，是真实需求，还是被营销制造的幻觉？",
        "孟子曰‘生于忧患，死于安乐’——过度追求即时快感，可能会让你陷入安逸的陷阱。",
        "柏拉图：‘节制是一种秩序，一种对于快乐与欲望的控制’——冲动消费的背后，是失控的欲望。",
        "蒙田：‘我们最豪迈、最光荣的事业，乃是生活得写意’——但写意不是放纵，而是理性的愉悦。"
    ],
    "其他": [
        "你花的不是钱，是你生命中为赚钱付出的时间碎片——这笔支出，是否配得上你的时间价值？",
        "伏尔泰：‘使人疲惫的不是远方的高山，而是鞋子里的一粒沙’——琐碎的非必要支出，会悄悄消耗你的财富。",
        "曾国藩‘克己复礼’——克制不必要的消费，是修身的开始。"
    ],
    # 收入标签
    "劳动所得": [
        "西塞罗说‘劳动是最可靠的财富来源’——每一分收入都是你时间与精力的凝结，值得被珍视。",
        "罗素：‘良好的生活是受爱激励并由知识引导的’——你的劳动收入，是爱与知识的双重回报。",
        "陶行知‘捧着一颗心来，不带半根草去’——劳动的价值，不止于收入，更在于自我实现。"
    ],
    "资本增值": [
        "巴菲特说‘投资是认知的变现’——资本的增长源于理性判断，而非运气。",
        "亚当·斯密：‘看不见的手引导着个人利益与社会利益的统一’——合理投资，是个人与社会的双赢。",
        "芒格：‘如果我知道我会死在哪里，我就永远不去那里’——投资的核心，是规避风险后的稳健增长。"
    ]
}

# --- 初始化数据存储和状态 ---
if "records" not in st.session_state:
    st.session_state.records = pd.DataFrame(columns=["日期", "金额", "类型", "分类", "哲学标签", "备注"])
    st.session_state.records["日期"] = pd.to_datetime(st.session_state.records["日期"])

if "form_state" not in st.session_state:
    st.session_state.form_state = {
        "selected_type": "支出",
        "category": "饮食",
        "philosophy_tag": "生存保障"
    }

# --- 页面布局 ---
st.subheader("1. 记录收支")
# *** 核心修复：将类型选择 Radio 按钮移到表单外面 ***
st.session_state.form_state["selected_type"] = st.radio(
    "选择类型", 
    ["收入", "支出"], 
    index=["收入", "支出"].index(st.session_state.form_state["selected_type"])
)

input_col, prompt_col = st.columns([2, 1])

with input_col:
    with st.form("record_form"):
        # 日期和金额输入
        date_col, amount_col = st.columns(2)
        with date_col:
            date = st.date_input("日期", datetime.today())
        with amount_col:
            amount = st.number_input("金额（元）", min_value=0.01, step=0.01)
        
        # 动态分类选择
        if st.session_state.form_state["selected_type"] == "支出":
            categories = ["饮食", "交通", "居住", "娱乐", "学习", "其他"]
        else:
            categories = ["薪资", "兼职", "理财收益", "其他"]
        
        if st.session_state.form_state["category"] not in categories:
            st.session_state.form_state["category"] = categories[0]
            
        st.session_state.form_state["category"] = st.selectbox(
            "分类", 
            categories,
            index=categories.index(st.session_state.form_state["category"])
        )

        # 动态哲学标签选择
        if st.session_state.form_state["selected_type"] == "支出":
            philosophy_tags = ["生存保障", "认知升级", "心灵滋养", "即时快感", "其他"]
        else:
            philosophy_tags = ["劳动所得", "资本增值", "其他"]
            
        if st.session_state.form_state["philosophy_tag"] not in philosophy_tags:
            st.session_state.form_state["philosophy_tag"] = philosophy_tags[0]
            
        st.session_state.form_state["philosophy_tag"] = st.selectbox(
            "哲学价值标签", 
            philosophy_tags,
            index=philosophy_tags.index(st.session_state.form_state["philosophy_tag"])
        )
            
        remark = st.text_input("备注（可选）")
        
        submit = st.form_submit_button("保存记录")
        if submit:
            new_record = pd.DataFrame([{
                "日期": date, 
                "金额": amount, 
                "类型": st.session_state.form_state["selected_type"], 
                "分类": st.session_state.form_state["category"], 
                "哲学标签": st.session_state.form_state["philosophy_tag"], 
                "备注": remark
            }])
            new_record["日期"] = pd.to_datetime(new_record["日期"])
            st.session_state.records = pd.concat([st.session_state.records, new_record], ignore_index=True)
            st.success("记录保存成功！")

with prompt_col:
    st.subheader("💡 哲思一刻")
    current_tag = st.session_state.form_state["philosophy_tag"]
    if current_tag in PHILOSOPHY_PROMPTS:
        prompts = PHILOSOPHY_PROMPTS[current_tag]
        random_prompt = random.choice(prompts)
        st.info(random_prompt)
    else:
        st.write("在这里记录你的消费/收入，思考它背后的价值...")

# 2. 数据展示区域
st.subheader("2. 收支记录")
st.dataframe(st.session_state.records)

# 3. 删除功能
if not st.session_state.records.empty:
    st.subheader("3. 管理记录")
    records_to_delete = st.multiselect("选择要删除的记录（可多选）", st.session_state.records.index)
    if st.button("删除选中的记录"):
        st.session_state.records = st.session_state.records.drop(records_to_delete).reset_index(drop=True)
        st.warning(f"已删除 {len(records_to_delete)} 条记录。")

# 4. 哲学化统计区域
st.subheader("4. 哲思分析")
if not st.session_state.records.empty:
    today = datetime.today()
    current_month = today.month
    current_year = today.year
    
    monthly_expenses = st.session_state.records[
        (st.session_state.records["类型"] == "支出") &
        (st.session_state.records["日期"].dt.year == current_year) &
        (st.session_state.records["日期"].dt.month == current_month)
    ]
    
    monthly_income = st.session_state.records[
        (st.session_state.records["类型"] == "收入") &
        (st.session_state.records["日期"].dt.year == current_year) &
        (st.session_state.records["日期"].dt.month == current_month)
    ]
    
    total_expenses = monthly_expenses["金额"].sum() if not monthly_expenses.empty else 0
    total_income = monthly_income["金额"].sum() if not monthly_income.empty else 0

    if not monthly_expenses.empty:
        valuable_tags = ["认知升级", "心灵滋养"]
        valuable_expenses = monthly_expenses[monthly_expenses["哲学标签"].isin(valuable_tags)]["金额"].sum()
        value_density = (valuable_expenses / total_expenses) * 100
        st.metric("本月价值密度（精神/成长支出占比）", f"{value_density:.1f}%")
        
        if value_density < 20:
            prompts = [
                "苏格拉底说：“未经审视的生活不值得过”—— 你的账本里，‘物质消费’占比过高，是否忽视了精神成长的需求？",
                "康德：“人是目的，而非手段”—— 别让物质消费成为生活的全部，精神成长才是人的核心价值。"
            ]
            st.warning(random.choice(prompts))
        
        avg_daily_exp = total_expenses / today.day
        impulse_threshold = avg_daily_exp * 5
        impulse_purchases = monthly_expenses[
            (monthly_expenses["金额"] > impulse_threshold) &
            (monthly_expenses["哲学标签"].isin(["即时快感", "其他"]))
        ]
        
        if not impulse_purchases.empty:
            prompts = [
                f"叔本华说：“欲望是痛苦的根源”—— 本月检测到 {len(impulse_purchases)} 笔大额的‘即时快感’消费。是真实需求，还是被欲望驱使的冲动？",
                f"马可·奥勒留：“你拥有的是现在”—— 但当下的冲动消费，可能会透支未来的从容。"
            ]
            st.warning(random.choice(prompts))

    if total_income > 0:
        monthly_saving = total_income - total_expenses
        saving_rate = (monthly_saving / total_income) * 100 if total_income > 0 else 0
        st.metric("本月储蓄率", f"{saving_rate:.1f}%")

        if monthly_saving > 0:
            prompts = [
                f"本月净储蓄：{monthly_saving:.2f} 元\n\n西塞罗说：“财富是品德的仆人，而非主人”—— 储蓄不是‘吝啬’，是给未来的‘选择权’。",
                f"本月净储蓄：{monthly_saving:.2f} 元\n\n富兰克林：“节约一分钱，就等于赚了一分钱”—— 稳健的储蓄，是财富积累的基石。"
            ]
            st.success(random.choice(prompts))
        elif monthly_saving < 0:
            prompts = [
                f"本月超支：{abs(monthly_saving):.2f} 元\n\n荀子曰：“强本而节用，则天不能贫”—— 本月支出超出收入，需要审视消费结构。",
                f"本月超支：{abs(monthly_saving):.2f} 元\n\n司马光：“由俭入奢易，由奢入俭难”—— 及时调整消费习惯，回归理性。"
            ]
            st.error(random.choice(prompts))
else:
    st.info("暂无收支记录，快去添加第一条记录吧！")

# --- 5. 数据可视化 ---
st.subheader("5. 数据可视化")
if not st.session_state.records.empty:
    tab1, tab2, tab3 = st.tabs(["支出分类占比", "月度收支趋势", "哲学标签分布"])

    with tab1:
        if not monthly_expenses.empty:
            expense_by_category = monthly_expenses.groupby("分类")["金额"].sum().reset_index()
            fig = px.pie(expense_by_category, values='金额', names='分类', title=f'{current_year}年{current_month}月支出分类占比')
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.write("暂无本月支出数据。")

    with tab2:
        st.session_state.records['年月'] = st.session_state.records['日期'].dt.to_period('M')
        monthly_trend = st.session_state.records.groupby(['年月', '类型'])['金额'].sum().reset_index()
        monthly_trend['年月'] = monthly_trend['年月'].astype(str)
        
        fig = go.Figure()
        income_data = monthly_trend[monthly_trend['类型'] == '收入']
        if not income_data.empty:
            fig.add_trace(go.Scatter(x=income_data['年月'], y=income_data['金额'], mode='lines+markers', name='收入'))
        
        expense_data = monthly_trend[monthly_trend['类型'] == '支出']
        if not expense_data.empty:
            fig.add_trace(go.Scatter(x=expense_data['年月'], y=expense_data['金额'], mode='lines+markers', name='支出'))

        fig.update_layout(title='月度收支趋势', xaxis_title='年月', yaxis_title='金额（元）', template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)
        st.session_state.records.drop(columns=['年月'], inplace=True)

    with tab3:
        all_expenses = st.session_state.records[st.session_state.records["类型"] == "支出"]
        if not all_expenses.empty:
            expense_by_philosophy = all_expenses.groupby("哲学标签")["金额"].sum().reset_index()
            fig = px.bar(expense_by_philosophy, x='哲学标签', y='金额', title='支出按哲学标签分布', color='金额', color_continuous_scale='Viridis')
            fig.update_layout(xaxis_title='哲学标签', yaxis_title='总金额（元）')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.write("暂无支出数据。")
else:
    st.info("暂无收支记录，无法生成图表。")
