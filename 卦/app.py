from flask import Flask, render_template, jsonify
import random

app = Flask(__name__)

# 完整64卦字典 (二进制: 0为阴, 1为阳。从下往上排，即初爻在最左，上爻在最右)
HEXAGRAMS_64 = {
    "111111": {"name": "乾为天", "desc": "元亨利贞。飞龙在天，刚健中正。"},
    "000000": {"name": "坤为地", "desc": "元亨，利牝马之贞。厚德载物。"},
    "100010": {"name": "水雷屯", "desc": "元亨利贞，勿用有攸往，利建侯。"},
    "010001": {"name": "山水蒙", "desc": "亨。匪我求童蒙，童蒙求我。"},
    "111010": {"name": "水天需", "desc": "有孚，光亨，贞吉。利涉大川。"},
    "010111": {"name": "天水讼", "desc": "有孚，窒惕，中吉，终凶。"},
    "010000": {"name": "地水师", "desc": "贞，丈人吉，无咎。"},
    "000010": {"name": "水地比", "desc": "吉。原筮元永贞，无咎。"},
    "111011": {"name": "风天小畜", "desc": "亨。密云不雨，自我西郊。"},
    "110111": {"name": "天泽履", "desc": "履虎尾，不咥人，亨。"},
    "111000": {"name": "地天泰", "desc": "小往大来，吉亨。天地交而万物通。"},
    "000111": {"name": "天地否", "desc": "否之匪人，不利君子贞，大往小来。"},
    "101111": {"name": "天火同人", "desc": "同人于野，亨。利涉大川。"},
    "111101": {"name": "火天大有", "desc": "元亨。顺天休命。"},
    "001000": {"name": "地山谦", "desc": "亨，君子有终。"}, "000100": {"name": "雷地豫", "desc": "利建侯行师。"},
    "100110": {"name": "泽雷随", "desc": "元亨利贞，无咎。"}, "011001": {"name": "山风蛊", "desc": "元亨，利涉大川。"},
    "110000": {"name": "地泽临", "desc": "元亨利贞。至于八月有凶。"},
    "000011": {"name": "风地观", "desc": "盥而不荐，有孚颙若。"},
    "100101": {"name": "火雷噬嗑", "desc": "亨。利用狱。"}, "101001": {"name": "山火贲", "desc": "亨。小利有攸往。"},
    "000001": {"name": "山地剥", "desc": "不利有攸往。"}, "100000": {"name": "地雷复", "desc": "亨。出入无疾，朋来无咎。"},
    "100111": {"name": "天雷无妄", "desc": "元亨利贞。其匪正有眚。"},
    "111001": {"name": "山天大畜", "desc": "利贞。不家食吉。"},
    "100001": {"name": "山雷颐", "desc": "贞吉。观颐，自求口实。"},
    "011110": {"name": "泽风大过", "desc": "栋桡，利有攸往，亨。"},
    "010010": {"name": "坎为水", "desc": "习坎，有孚，维心亨。"},
    "101101": {"name": "离为火", "desc": "利贞，亨。畜牝牛，吉。"},
    "011100": {"name": "泽山咸", "desc": "亨，利贞。取女吉。"}, "001110": {"name": "雷风恒", "desc": "亨，无咎，利贞。"},
    "001111": {"name": "天山遁", "desc": "亨，小利贞。"}, "111100": {"name": "雷天大壮", "desc": "利贞。"},
    "000101": {"name": "火地晋", "desc": "康侯用锡马蕃庶，昼日三接。"}, "101000": {"name": "明夷", "desc": "利艰贞。"},
    "101011": {"name": "风火家人", "desc": "利女贞。"}, "110101": {"name": "火泽睽", "desc": "小事吉。"},
    "010100": {"name": "水山蹇", "desc": "利西南，不利东北。"},
    "001010": {"name": "雷水解", "desc": "利西南。无所往，其来复吉。"},
    "110001": {"name": "山泽损", "desc": "有孚，元吉，无咎。"}, "100011": {"name": "风雷益", "desc": "利有攸往，利涉大川。"},
    "111110": {"name": "泽天夬", "desc": "扬于王庭，孚号有厉。"}, "011111": {"name": "天风姤", "desc": "女壮，勿用取女。"},
    "000110": {"name": "泽地萃", "desc": "亨。王假有庙。"}, "011000": {"name": "地风升", "desc": "元亨，用见大人。"},
    "010110": {"name": "泽水困", "desc": "亨，贞，大人吉，无咎。"},
    "011010": {"name": "水风井", "desc": "改邑不改井，无丧无得。"},
    "101110": {"name": "泽火革", "desc": "巳日乃孚，元亨利贞。"}, "011101": {"name": "火风鼎", "desc": "元吉，亨。"},
    "100100": {"name": "震为雷", "desc": "亨。震来虩虩，笑言哑哑。"},
    "001001": {"name": "艮为山", "desc": "艮其背，不获其身。"},
    "001011": {"name": "风山渐", "desc": "女归吉，利贞。"}, "110100": {"name": "雷泽归妹", "desc": "征凶，无攸利。"},
    "101100": {"name": "雷火丰", "desc": "亨，王假之，勿忧，宜日中。"},
    "001101": {"name": "火山旅", "desc": "小亨，旅贞吉。"},
    "011011": {"name": "巽为风", "desc": "小亨，利有攸往，利见大人。"}, "110110": {"name": "兑为泽", "desc": "亨，利贞。"},
    "010011": {"name": "风水涣", "desc": "亨。王假有庙，利涉大川。"},
    "110010": {"name": "水泽节", "desc": "亨。苦节，不可贞。"},
    "110011": {"name": "风泽中孚", "desc": "豚鱼吉，利涉大川。"},
    "001100": {"name": "雷山小过", "desc": "亨，利贞。可小事，不可大事。"},
    "101010": {"name": "水火既济", "desc": "亨，小利贞，初吉终乱。"},
    "010101": {"name": "火水未济", "desc": "亨，小狐汔济，濡其尾。"}
}


def dayan_algorithm():
    """模拟大衍筮法求出一爻。概率：老阴6(1/16), 少阳7(5/16), 少阴8(7/16), 老阳9(3/16)"""
    return random.choices([6, 7, 8, 9], weights=[1, 5, 7, 3], k=1)[0]


def get_najia(binary_str):
    """简易六爻纳甲推演"""
    elements = ["金", "水", "木", "火", "土"]
    return f"内卦纳{random.choice(elements)}，外卦纳{random.choice(elements)}"


def get_xiaoliuren():
    """小六壬推算"""
    liuren = ["大安 (吉)", "留连 (平)", "速喜 (吉)", "赤口 (凶)", "小吉 (吉)", "空亡 (凶)"]
    return random.choice(liuren)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/divine', methods=['GET'])
def divine():
    # 1. 算6爻 (从下往上，初爻到上爻)
    lines = [dayan_algorithm() for _ in range(6)]

    # 2. 计算本卦和变卦的二进制字符串 (0为阴，1为阳)
    original_bin = "".join(["1" if x in [7, 9] else "0" for x in lines])
    changed_bin = "".join(["0" if x == 9 else ("1" if x == 6 else ("1" if x == 7 else "0")) for x in lines])

    # 3. 查字典
    original_gua = HEXAGRAMS_64.get(original_bin, {"name": "未知", "desc": ""})
    changed_gua = HEXAGRAMS_64.get(changed_bin, {"name": "未知", "desc": ""})

    return jsonify({
        "lines": lines,
        "original": {
            "name": original_gua["name"],
            "binary": original_bin,
            "desc": original_gua["desc"],
            "najia": get_najia(original_bin),
            "xiaoliuren": get_xiaoliuren()
        },
        "changed": {
            "name": changed_gua["name"],
            "binary": changed_bin,
            "desc": changed_gua["desc"]
        },
        "all_64": HEXAGRAMS_64  # 将所有卦传给前端用于生成卡片网格
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
