from pathlib import Path
import pandas as pd
import streamlit as st

# ===== 경로 설정 =====
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / 'bass_models.csv'
IMAGE_DIR = BASE_DIR / 'images'

IMAGE_PATHS = {
    'hero': IMAGE_DIR / 'hero_banner.png',
    'structure': IMAGE_DIR / 'bass_structure.png',
    'precision': IMAGE_DIR / 'precision_bass.png',
    'jazz': IMAGE_DIR / 'jazz_bass.png',
    'humbucker': IMAGE_DIR / 'humbucker_bass.png',
    'modern5': IMAGE_DIR / 'modern_5string_bass.png',
}

ANY = '상관없음'
BANDS = [
    '50만 원 미만', '50~100만 원 미만', '100~200만 원 미만',
    '200~300만 원 미만', '300~500만 원 미만', '500만 원 이상'
]
FIELDS = {
    'strings': '현의 개수', 'pickup': '픽업 조합', 'electronics': '전자 회로',
    'weight': '무게', 'frets': '프렛 수', 'scale': '스케일 길이',
    'body_wood': '바디 목재', 'fingerboard': '지판 목재'
}
WOOD = {
    'Alder': '앨더', 'Ash': '애쉬', 'Swamp Ash': '스왐프 애쉬', 'Mahogany': '마호가니',
    'African Mahogany': '아프리칸 마호가니', 'Maple': '메이플', 'Poplar': '포플러',
    'Okoume': '오쿠메', 'Walnut': '월넛', 'Rosewood': '로즈우드', 'Ebony': '에보니',
    'Pau Ferro': '파우페로', 'Laurel': '로렐', 'Richlite': '리치라이트',
    'Purpleheart': '퍼플하트', 'Panga Panga': '팡가팡가', 'Roasted Maple': '로스티드 메이플',
    'Basswood': '배스우드'
}


def inject_css():
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }
        .hero-caption {
            background: #f8f4ec;
            border: 1px solid #e6dccb;
            border-radius: 16px;
            padding: 1rem 1.2rem;
            margin-top: 0.5rem;
            margin-bottom: 1.5rem;
        }
        .info-card {
            background: #fbf8f1;
            border: 1px solid #eadfce;
            border-radius: 16px;
            padding: 1rem;
            height: 100%;
        }
        .hero-caption, .hero-caption strong,
        .info-card, .info-card h4, .info-card p {
            color: #332b20 !important;
        }
        .small-note {
            color: #7a6d59;
            font-size: 0.92rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data

def load_data():
    df = pd.read_csv(DATA_PATH, encoding='utf-8-sig')
    df = df.replace(r'^\s*$', pd.NA, regex=True)
    for col in ['price', 'strings', 'weight', 'frets', 'featured']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    if 'scale' in df.columns:
        df['scale'] = df['scale'].astype('string').str.replace(r'\.0$', '', regex=True)
    return df


def image_exists(key):
    path = IMAGE_PATHS.get(key)
    return path is not None and path.exists()


def show_local_image(key, caption=None, use_container_width=True):
    path = IMAGE_PATHS.get(key)
    if path and path.exists():
        st.image(str(path), caption=caption, use_container_width=use_container_width)
        return True
    return False


def display_value(col, value):
    if pd.isna(value):
        return '정보 없음'
    if col == 'price':
        return f'{int(value):,}원'
    if col == 'strings':
        return f'{int(value)}현'
    if col == 'frets':
        return f'{int(value)}프렛'
    if col == 'weight':
        return f'{float(value):g}kg'
    if col == 'scale':
        return f'{value}인치' if str(value).replace('.', '', 1).isdigit() else str(value)
    if col in ['body_wood', 'fingerboard']:
        return ' / '.join(WOOD.get(x.strip(), x.strip()) for x in str(value).split('/'))
    return str(value)


def model_name(row):
    variant = f" ({row['variant']})" if 'variant' in row and pd.notna(row['variant']) else ''
    return f"{row['brand']} {row['model']}{variant}"


def model_card(row, unknown=None):
    with st.container(border=True):
        st.subheader(model_name(row))
        st.markdown(f"**{display_value('price', row['price'])}**")
        if 'description' in row and pd.notna(row['description']):
            st.write(row['description'])
        if unknown:
            st.warning('선택한 조건 중 미확인: ' + ', '.join(unknown))
        specs = pd.DataFrame({
            '항목': list(FIELDS.values()),
            '사양': [display_value(k, row[k]) for k in FIELDS]
        })
        with st.expander('전체 스펙 보기'):
            st.dataframe(specs, hide_index=True, use_container_width=True)
            if pd.notna(row.get('weight_basis')):
                st.caption('무게 기준: ' + str(row['weight_basis']))
            if pd.notna(row.get('spec_status')):
                st.caption(str(row['spec_status']))
        links = st.columns(2)
        for column, field, label in [
            (links[0], 'official_url', '제조사 정보'),
            (links[1], 'shop_url', '판매처 / 판매 목록')
        ]:
            url = row.get(field)
            if pd.notna(url) and str(url).startswith(('https://', 'http://')):
                column.link_button(label, str(url), use_container_width=True)
        if pd.notna(row.get('updated_date')):
            st.caption('조사일: ' + str(row['updated_date']) + ' · 가격 및 재고는 변동될 수 있습니다.')


def bass_home(df):
    st.title('베이스 알아보기')

    if show_local_image('hero'):
        st.markdown(
            """
            <div class="hero-caption">
                <strong>Bass Finder</strong>는 베이스의 기본 지식을 익히고,
                예산과 원하는 사양에 맞는 모델을 탐색할 수 있도록 만든 웹앱입니다.
                왼쪽 메뉴에서 가격대별 추천과 맞춤형 검색을 이용해 보세요.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown('**음악의 중심을 만드는 악기, 일렉트릭 베이스**')
        st.write('Bass Finder는 베이스의 기본 지식을 익히고, 예산과 원하는 사양에 맞는 모델을 탐색할 수 있는 웹앱입니다.')

    a, b, c = st.columns(3)
    a.metric('등록 모델·세부 사양', len(df))
    b.metric('브랜드', df['brand'].nunique())
    c.metric('검색 항목', 9)

    st.divider()
    st.header('1. 베이스의 역사')
    st.write(
        '전통적으로 콘트라베이스는 합주에서 저음역을 담당했습니다. '
        '1951년 등장한 Fender Precision Bass는 프렛을 갖춘 솔리드 바디 전기 베이스의 대중화에 중요한 역할을 했습니다. '
        '이후 Jazz Bass, StingRay, 현대적인 5현·6현 베이스 등 다양한 설계가 등장하며 선택지가 크게 넓어졌습니다.'
    )

    st.header('2. 음악에서 베이스가 하는 역할')
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="info-card"><h4>리듬</h4><p>드럼과 함께 박자와 그루브를 형성합니다.</p></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="info-card"><h4>화성</h4><p>근음과 연결음을 통해 코드 진행의 중심을 잡아 줍니다.</p></div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="info-card"><h4>멜로디</h4><p>곡에 따라 리프, 필인, 솔로 등 독립적인 라인을 연주합니다.</p></div>', unsafe_allow_html=True)

    st.subheader('베이스의 역할을 들어보기')
    v1, v2 = st.columns(2)
    v1.link_button('Muse - Hysteria 영상 검색', 'https://www.youtube.com/results?search_query=Muse+Hysteria+official', use_container_width=True)
    v2.link_button('Tom Misch - Disco Yes 영상 검색', 'https://www.youtube.com/results?search_query=Tom+Misch+Disco+Yes+official', use_container_width=True)

    st.divider()
    st.header('3. 베이스의 기본 구조')
    structure_shown = show_local_image('structure', caption='베이스의 기본 구조')
    if not structure_shown:
        st.info('구조 설명 이미지를 images 폴더에 넣으면 이 영역에 표시됩니다.')
    with st.expander('구조 설명 텍스트로 보기'):
        st.write('- **헤드 / 튜너**: 줄을 감고 음정을 맞추는 부분입니다.')
        st.write('- **너트**: 줄의 시작점을 잡아 주는 부품입니다.')
        st.write('- **넥 / 지판 / 프렛**: 왼손으로 음을 누르는 핵심 영역입니다.')
        st.write('- **바디**: 전체 구조를 지탱하고 픽업, 브릿지 등을 담고 있습니다.')
        st.write('- **픽업**: 줄의 진동을 전기 신호로 바꿉니다.')
        st.write('- **브릿지**: 줄을 고정하고 음정과 액션에 영향을 줍니다.')
        st.write('- **컨트롤 노브 / 출력 잭**: 볼륨·톤 조절 및 케이블 연결에 쓰입니다.')

    st.divider()
    st.header('4. 대표적인 베이스 유형')
    tabs = st.tabs(['Precision Bass (P)', 'Jazz Bass (J)', 'Humbucker Bass (H)', 'Modern 5-string'])

    with tabs[0]:
        show_local_image('precision', caption='Precision Bass (P)')
        st.write('스플릿 코일 P 픽업을 사용하는 대표적인 설계입니다. 굵고 단단한 저음이 특징이며 록, 팝 등에서 많이 쓰입니다.')
    with tabs[1]:
        show_local_image('jazz', caption='Jazz Bass (J)')
        st.write('두 개의 J 픽업을 통해 밝고 선명한 톤부터 부드러운 톤까지 폭넓게 만들 수 있습니다.')
    with tabs[2]:
        show_local_image('humbucker', caption='Humbucker Bass (H)')
        st.write('험버커 픽업을 사용해 출력이 강하고 존재감 있는 사운드를 내는 유형입니다.')
    with tabs[3]:
        show_local_image('modern5', caption='Modern 5-string Bass')
        st.write('낮은 B현을 포함한 5현 베이스로, 넓은 음역과 현대적인 연주성을 제공합니다.')

    st.divider()
    st.header('5. 스펙 용어 알아보기')
    terms = [
        ('현의 개수', '4현이 가장 일반적이며, 5현은 보통 낮은 B현을 추가합니다.'),
        ('픽업 조합', 'P는 스플릿 코일, J는 재즈형, H는 험버커를 뜻하는 약칭입니다.'),
        ('전자 회로', '패시브는 일반적으로 배터리 없이 작동하고, 액티브는 전원이 필요한 회로를 사용합니다.'),
        ('무게', '같은 모델도 개체마다 무게가 다를 수 있으므로 참고용으로 보는 것이 좋습니다.'),
        ('프렛 수', '연주 가능한 음역과 관련됩니다.'),
        ('스케일 길이', '너트부터 브릿지까지의 유효 현 길이입니다. 멀티스케일은 현마다 길이가 다릅니다.'),
        ('바디 및 지판 목재', '무게, 촉감, 반응성 등에 영향을 줄 수 있으나 목재만으로 소리를 단정하기는 어렵습니다.')
    ]
    for title, desc in terms:
        with st.expander(title):
            st.write(desc)

    st.caption('역사 참고: Fender 공식 사이트 · 음색 설명은 일반적인 경향이며 실제 소리는 악기와 연주 방식에 따라 달라질 수 있습니다.')


def bass_recommend(df):
    st.title('가격대별 베이스 추천')
    st.write('국내 신품 판매 가격을 기준으로 예산에 맞는 대표 모델을 소개합니다. 가격대는 실력 등급이 아닙니다.')
    band = st.selectbox('가격대 선택', BANDS, key='recommend_band')
    subset = df[df['price_band'] == band].sort_values('price')
    featured = subset[subset['featured'] == 1]
    st.metric('등록 모델·세부 사양', len(subset))
    st.subheader('대표 추천 모델')
    st.caption('판매량 순위가 아니라 가격대와 브랜드 다양성을 고려한 선정입니다.')
    if featured.empty:
        st.info('이 가격대의 대표 모델은 아직 선정되지 않았습니다.')
    for _, row in featured.iterrows():
        model_card(row)
    st.divider()
    st.subheader('그 밖의 모델 및 브랜드')
    others = subset[subset['featured'] != 1]
    if not others.empty:
        st.write(' / '.join(sorted(others['brand'].dropna().unique())))
        show_table(others)
    else:
        st.caption('추가 모델이 없습니다.')


def show_table(df):
    table = pd.DataFrame({
        '모델': df.apply(model_name, axis=1),
        '가격': df['price'].map(lambda x: display_value('price', x))
    })
    for k, label in FIELDS.items():
        table[label] = df[k].map(lambda x: display_value(k, x))
    st.dataframe(table.reset_index(drop=True), hide_index=True, use_container_width=True)


def choices(df, col):
    vals = df[col].dropna().unique().tolist()
    if col in ['strings', 'frets']:
        return [ANY] + sorted(vals)
    if col == 'body_wood':
        vals = sorted({part.strip() for v in vals for part in str(v).split('/')})
    return [ANY] + sorted(vals, key=str)


def filter_models(df, band, conditions):
    # 명백히 불일치하는 모델만 제외. 미확인 값은 통과시키고 별도로 기록.
    result = df[df['price_band'] == band].copy()
    unknown = {i: [] for i in result.index}

    for field, wanted in conditions.items():
        if wanted == ANY:
            continue
        missing = result[field].isna()

        if field == 'weight':
            match = result[field].le(wanted)
        elif field == 'electronics' and wanted in ['패시브', '액티브']:
            match = result[field].isin([wanted, '액티브·패시브 전환'])
        elif field == 'body_wood':
            match = result[field].map(lambda x: pd.notna(x) and wanted in [s.strip() for s in str(x).split('/')])
        else:
            match = result[field].eq(wanted)

        for i in result.index[missing]:
            unknown[i].append(FIELDS[field])
        result = result[missing | match.fillna(False)]

    result['unknown_fields'] = [unknown[i] for i in result.index]
    result['unknown_count'] = result['unknown_fields'].map(len)
    return result


def bass_finder(df):
    st.title('맞춤형 베이스 찾기')
    st.write('예산과 원하는 스펙을 선택하세요. 확인되지 않은 사양은 검색에서 제외하지 않고 별도로 표시합니다.')

    with st.form('search_form'):
        band = st.selectbox('가격대 (필수)', BANDS)
        cols = st.columns(2)
        conditions = {}

        for i, (field, label) in enumerate(FIELDS.items()):
            opts = [ANY, 3.5, 4.0, 4.2, 4.5] if field == 'weight' else choices(df, field)
            if field == 'pickup':
                opts = [ANY, 'P', 'JJ', 'PJ', 'H', 'HH', 'JH', 'PP', 'SS', '기타']
            if field == 'scale':
                opts = [ANY, '30', '32', '33', '34', '35', '36', '멀티스케일']
            if field == 'frets':
                opts = [ANY, 20, 21, 22, 24]
            if field == 'strings':
                opts = [ANY, 4, 5, 6]

            def fmt(v, f=field):
                if v == ANY:
                    return ANY
                return display_value(f, v) + (' 이하' if f == 'weight' else '')

            conditions[field] = cols[i % 2].selectbox(label, opts, format_func=fmt)

        submitted = st.form_submit_button('베이스 찾기', type='primary', use_container_width=True)

    if submitted:
        st.session_state['bass_query'] = (band, conditions)
    if 'bass_query' not in st.session_state:
        return

    band, conditions = st.session_state['bass_query']
    result = filter_models(df, band, conditions)

    st.divider()
    chosen = [FIELDS[k] + ': ' + display_value(k, v) for k, v in conditions.items() if v != ANY]
    st.caption('검색 조건: ' + band + (' / ' + ' / '.join(chosen) if chosen else ''))

    a, b, c = st.columns(3)
    a.metric('전체 결과', len(result))
    b.metric('선택 조건 확인', int((result['unknown_count'] == 0).sum()))
    c.metric('추가 확인 필요', int((result['unknown_count'] > 0).sum()))

    if result.empty:
        st.info('조건에 맞는 모델이 없습니다. 검색 조건을 완화해 보세요.')
        return

    sort = st.radio('정렬', ['가격 낮은 순', '가격 높은 순'], horizontal=True)
    result = result.sort_values(['unknown_count', 'price'], ascending=[True, sort == '가격 낮은 순'])

    st.subheader('모델 비교')
    selected = st.multiselect(
        '비교할 모델 (최대 3개)',
        result.index.tolist(),
        format_func=lambda i: model_name(result.loc[i]),
        max_selections=3,
        key='compare_' + str(band)
    )
    if selected:
        comparison = {
            model_name(result.loc[i]) + f' [#{i + 1}]': [display_value(k, result.loc[i, k]) for k in ['price', *FIELDS]]
            for i in selected
        }
        st.dataframe(pd.DataFrame(comparison, index=['가격', *FIELDS.values()]), use_container_width=True)

    for title, group in [
        ('선택 조건이 확인된 모델', result[result['unknown_count'] == 0]),
        ('추가 확인이 필요한 모델', result[result['unknown_count'] > 0])
    ]:
        st.subheader(f'{title} ({len(group)}개)')
        if group.empty:
            st.caption('해당 모델 없음')
            continue

        page_count = (len(group) + 7) // 8
        page = st.selectbox('결과 페이지', list(range(1, page_count + 1)), key='page_' + title)
        for _, row in group.iloc[(page - 1) * 8: page * 8].iterrows():
            model_card(row, row['unknown_fields'])

    st.caption('미확인 모델은 조건 일치가 보장되지 않습니다. 구매 전에 세부 사양을 다시 확인하세요.')


def main():
    st.set_page_config(page_title='Bass Finder', page_icon='🎸', layout='wide')
    inject_css()

    st.sidebar.title('Bass Finder')
    st.sidebar.caption('Find your next bass.')
    menu = st.sidebar.radio('메뉴', ['베이스 알아보기', '가격대별 추천', '맞춤형 모델 찾기'])
    st.sidebar.divider()
    st.sidebar.caption('국내 신품 가격 기준 · 미확인 사양은 별도 표시')

    available_images = sum(path.exists() for path in IMAGE_PATHS.values())
    st.sidebar.caption(f'설명용 이미지 {available_images}/6개 연결됨')

    try:
        df = load_data()
    except (OSError, ValueError) as e:
        st.error(f'데이터 파일을 불러올 수 없습니다: {e}')
        return

    if menu == '베이스 알아보기':
        bass_home(df)
    elif menu == '가격대별 추천':
        bass_recommend(df)
    else:
        bass_finder(df)


if __name__ == '__main__':
    main()
