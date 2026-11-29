from __future__ import annotations
import pandas as pd
import streamlit as st
from modules import marketplace

CROPS = ['Maize', 'Rice', 'Soybean', 'Groundnut', 'Cowpea', 'Tomato', 'Onion',
         'Pepper', 'Cassava', 'Yam', 'Sorghum', 'Millet', 'Mango', 'Other']
UNITS = ['kg', 'bag', 'crate', 'tonne', 'basket', 'sack']
STATUSES = ['Pending', 'Accepted', 'Completed', 'Cancelled']

def _money(v):
    return f'GH₵{float(v):,.2f}'

def render():
    marketplace.ensure_schema()
    user = st.session_state.get('portal_user')
    st.title('🛒 Farmer-to-Buyer Marketplace')
    st.caption('A direct connection between farmers and produce buyers.')
    browse, sell, orders = st.tabs(['Browse Produce', 'Sell Produce', 'Orders & Requests'])

    with browse:
        st.subheader('Available produce')
        search = st.text_input('Search by crop, location or description',
                               placeholder='e.g. maize, Tamale, rice', key='market_search')
        listings = marketplace.get_listings(search=search)
        if not listings:
            st.info('No matching produce listings are available yet.')
        for item in listings:
            with st.container(border=True):
                left, right = st.columns([3, 1])
                with left:
                    st.markdown(f"### {item['crop']}")
                    st.write(f"**Available:** {item['quantity']:,.2f} {item['unit']}  \\n**Location:** {item['location']}  \\n**Seller:** {item['seller_name']}")
                    if item.get('description'):
                        st.write(item['description'])
                with right:
                    st.metric('Price per unit', _money(item['price_per_unit']))
                with st.expander('Contact / Request this produce'):
                    st.write(f"Seller contact: **{item['seller_phone']}**")
                    with st.form(f"market_order_{item['id']}"):
                        name = st.text_input('Your name', value=user.get('full_name', '') if user else '')
                        phone = st.text_input('Your phone number', value=user.get('phone', '') if user else '')
                        qty = st.number_input(f"Quantity requested ({item['unit']})",
                            min_value=0.01, max_value=max(float(item['quantity']), 0.01),
                            value=min(1.0, max(float(item['quantity']), 0.01)), step=0.5)
                        message = st.text_area('Message to seller (optional)')
                        if st.form_submit_button('Send purchase request', type='primary'):
                            if not name.strip() or not phone.strip():
                                st.error('Please enter your name and phone number.')
                            else:
                                try:
                                    marketplace.create_order(listing_id=item['id'],
                                        buyer_user_id=user.get('id') if user else None,
                                        buyer_name=name, buyer_phone=phone,
                                        requested_quantity=qty, message=message)
                                    st.success('Your request has been sent to the farmer.')
                                    st.rerun()
                                except ValueError as exc:
                                    st.error(str(exc))

    with sell:
        st.subheader('List your produce')
        if not user:
            st.warning('Please sign in through Farmer Portal before listing produce.')
            st.info('Open Farmer Portal in the sidebar, sign in, then return here.')
        else:
            with st.form('market_create_listing', clear_on_submit=True):
                st.write(f"Listing as **{user.get('full_name', 'Farmer')}**")
                c1, c2 = st.columns(2)
                with c1:
                    crop = st.selectbox('Crop', CROPS)
                    quantity = st.number_input('Quantity available', min_value=0.01, value=1.0, step=1.0)
                    unit = st.selectbox('Unit', UNITS)
                    price = st.number_input('Price per unit (GH₵)', min_value=0.01, value=1.0, step=1.0)
                with c2:
                    location = st.text_input('Farm / collection location', value=user.get('location', ''))
                    phone = st.text_input('Contact phone', value=user.get('phone', ''))
                    description = st.text_area('Produce details (quality, harvest date, delivery, etc.)')
                if st.form_submit_button('Publish produce listing', type='primary'):
                    if not location.strip() or not phone.strip():
                        st.error('Please provide a location and contact phone number.')
                    else:
                        marketplace.create_listing(seller_user_id=user.get('id'),
                            seller_name=user.get('full_name', 'Farmer'), seller_phone=phone,
                            crop=crop, quantity=quantity, unit=unit, price_per_unit=price,
                            location=location, description=description)
                        st.success('Your produce is now listed in the marketplace.')
                        st.rerun()
            st.divider()
            st.subheader('Your listings')
            for item in marketplace.get_seller_listings(user.get('id')):
                with st.container(border=True):
                    a, b, c = st.columns([3, 1, 1])
                    a.write(f"**{item['crop']}** — {item['quantity']:,.2f} {item['unit']}")
                    b.write(item['status'])
                    if item['status'] == 'Available' and c.button('Mark sold', key=f"sold_{item['id']}"):
                        marketplace.update_listing_status(item['id'], user.get('id'), 'Sold')
                        st.rerun()

    with orders:
        st.subheader('Purchase requests received')
        if not user:
            st.info('Sign in to view orders linked to your farmer account.')
        else:
            received = marketplace.get_seller_orders(user.get('id'))
            if not received:
                st.caption('You have not received any purchase requests yet.')
            for order in received:
                with st.container(border=True):
                    st.markdown(f"**{order['crop']}** — Request #{order['id']}")
                    st.write(f"Buyer: {order['buyer_name']} ({order['buyer_phone']})  \\nRequested: {order['requested_quantity']:,.2f} {order['unit']}  \\nStatus: **{order['status']}**")
                    if order.get('message'):
                        st.write(f"Message: {order['message']}")
                    if order['status'] in ('Pending', 'Accepted'):
                        new_status = st.selectbox('Update request status', STATUSES,
                            index=STATUSES.index(order['status']), key=f"order_status_{order['id']}")
                        if st.button('Save status', key=f"save_order_{order['id']}"):
                            marketplace.update_order_status(order['id'], user.get('id'), new_status)
                            st.success('Order status updated.')
                            st.rerun()
            st.divider()
            st.subheader('Your purchase requests')
            placed = marketplace.get_buyer_orders(user.get('id'))
            if placed:
                rows = [{'Crop': x['crop'],
                         'Quantity requested': f"{x['requested_quantity']:,.2f} {x['unit']}",
                         'Seller': x['seller_name'], 'Seller phone': x['seller_phone'],
                         'Status': x['status']} for x in placed]
                st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            else:
                st.caption('You have not submitted any purchase requests yet.')
