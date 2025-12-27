import streamlit as st
from parking_lot import ParkingLot, Car, Bike, ParkingFullError
from datetime import datetime


def get_lot(capacity=5):
    if 'lot' not in st.session_state:
        st.session_state.lot = ParkingLot(capacity)
        st.session_state.log = []
    return st.session_state.lot


def append_log(msg: str):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    line = f'[{ts}] {msg}'
    st.session_state.log.append(line + '\n')


st.set_page_config(page_title='Parking Lot', layout='wide')
st.title('Automated Parking Lot — Streamlit')

with st.sidebar:
    capacity = st.number_input('Capacity', min_value=1, max_value=50, value=5, step=1)
    if 'lot' in st.session_state and st.session_state.lot.capacity != capacity:
        if st.button('Reset lot to new capacity'):
            st.session_state.lot = ParkingLot(int(capacity))
            st.session_state.log = []
    st.markdown('---')
    st.markdown('Controls')
    if st.button('Clear log'):
        st.session_state.log = []

lot = get_lot(capacity)

col1, col2 = st.columns([2, 3])

with col1:
    st.subheader('Park / Remove')
    vtype = st.selectbox('Vehicle type', ['Car', 'Bike'])
    license_plate = st.text_input('License plate')
    park_btn = st.button('Park nearest')
    remove_btn = st.button('Remove by license')

    if park_btn:
        if not license_plate.strip():
            st.warning('Enter license plate')
        else:
            v = Car(license_plate.strip()) if vtype == 'Car' else Bike(license_plate.strip())
            try:
                slot = lot.park_vehicle(v)
                append_log(f'Parked {v} in slot {slot}')
            except ParkingFullError:
                st.warning('Parking lot is full')
    if remove_btn:
        if not license_plate.strip():
            st.warning('Enter license plate')
        else:
            try:
                res = lot.remove_vehicle_by_license(license_plate.strip())
                append_log(f"Removed {res['vehicle']} — hours={res['hours']} fee=${res['fee']}")
            except ValueError as e:
                st.info(str(e))

    st.markdown('---')
    st.subheader('Actions')
    if st.button('Save log'):
        if st.session_state.log:
            st.download_button('Download log', data=''.join(st.session_state.log), file_name='parking_log.txt')
        else:
            st.info('No log to save')

with col2:
    st.subheader('Slots')
    cols = min(5, lot.capacity)
    rows = (lot.capacity + cols - 1) // cols
    for r in range(rows):
        cols_widgets = st.columns(cols)
        for c in range(cols):
            slot_id = r * cols + c + 1
            if slot_id > lot.capacity:
                cols_widgets[c].write('')
                continue
            rec = lot.slots[slot_id]
            if rec is None:
                if cols_widgets[c].button(f'Slot {slot_id}\n(Empty)', key=f'park_{slot_id}'):
                    # park into this slot
                    if not license_plate.strip():
                        st.warning('Enter license plate')
                    else:
                        v = Car(license_plate.strip()) if vtype == 'Car' else Bike(license_plate.strip())
                        lot.slots[slot_id] = {'vehicle': v, 'entry': datetime.now()}
                        append_log(f'Parked {v} in slot {slot_id}')
            else:
                v = rec['vehicle']
                t = rec['entry'].strftime('%H:%M')
                if cols_widgets[c].button(f'{slot_id}: {v.license_plate}\n{v.__class__.__name__} @ {t}', key=f'remove_{slot_id}'):
                    res = lot.remove_vehicle(slot_id)
                    append_log(f"Removed {res['vehicle']} from slot {slot_id} — hours={res['hours']} fee=${res['fee']}")

st.markdown('---')
st.subheader('Session log')
st.text_area('Log', value=''.join(st.session_state.log) if 'log' in st.session_state else '', height=200)

st.caption('Developed by AKbar Pirzada')


