from flask import Flask, render_template, request, redirect, url_for, flash
from flask import jsonify
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Date, Time, ForeignKey, Numeric
from sqlalchemy.orm import declarative_base, relationship, sessionmaker, scoped_session
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

engine = create_engine(app.config['SQLALCHEMY_DATABASE_URI'], echo=False, pool_pre_ping=True)
Session = scoped_session(sessionmaker(bind=engine, autoflush=False))
Base = declarative_base()

# ---------- Models ----------
class Contact(Base):
    __tablename__ = 'contacts'
    id = Column(Integer, primary_key=True)
    lead_source = Column(String(100))
    lead_for = Column(String(100))
    lead_priority = Column(String(50))
    contact_person = Column(String(120))
    company_name = Column(String(150))
    mobile_no = Column(String(20))
    whatsapp_no = Column(String(20))
    email_id = Column(String(150))
    address = Column(Text)
    country = Column(String(80))
    state = Column(String(80))
    city = Column(String(80))
    pincode = Column(String(20))
    reference_pname = Column(String(120))
    reference_pname_no = Column(String(20))
    estimate_amnt = Column(Numeric(12,2), default=0)
    followupdate = Column(Date)  # initial followup date (optional)
    remarks = Column(Text)
    employee = Column(String(120))
    gstno = Column(String(30))
    created_at = Column(DateTime, default=datetime.utcnow)

    followup = relationship("Followup", back_populates="contact", uselist=False, cascade="all, delete-orphan")
    history = relationship("FollowupHistory", back_populates="contact", cascade="all, delete-orphan")

class Followup(Base):
    __tablename__ = 'followups'
    id = Column(Integer, primary_key=True)
    contact_id = Column(Integer, ForeignKey('contacts.id', ondelete="CASCADE"), index=True, nullable=False)
    lead_source = Column(String(100))
    lead_for = Column(String(100))
    lead_priority = Column(String(50))
    followup_date_nxt = Column(Date)
    followup_time_nxt = Column(Time)
    status = Column(String(50))             # e.g. Open / In Progress / Closed
    lead_status = Column(String(50))        # e.g. Hot / Warm / Cold
    lead_sub_status = Column(String(50))    # e.g. Negotiation / Proposal / Demo
    estimate_amount = Column(Numeric(12,2), default=0)
    closed_amount = Column(Numeric(12,2), default=0)
    lead_followup = Column(Text)            # latest note / reporting details snippet
    reporting_details = Column(Text)        # full reporting details (latest edit snapshot)
    fy_code = Column(String(20))
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    contact = relationship("Contact", back_populates="followup")

class FollowupHistory(Base):
    __tablename__ = 'followup_history'
    id = Column(Integer, primary_key=True)
    contact_id = Column(Integer, ForeignKey('contacts.id', ondelete="CASCADE"), index=True, nullable=False)
    followup_date = Column(Date)
    followup_time = Column(Time)
    reporting_details = Column(Text)
    status = Column(String(50))
    lead_status = Column(String(50))
    lead_sub_status = Column(String(50))
    estimate_amount = Column(Numeric(12,2), default=0)
    closed_amount = Column(Numeric(12,2), default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    contact = relationship("Contact", back_populates="history")

# ---------- Helpers ----------
def init_db():
    Base.metadata.create_all(engine)

@app.teardown_appcontext
def remove_session(exception=None):
    Session.remove()

# ---------- Routes ----------
@app.route('/')
def index():
    return redirect(url_for('contacts'))

# Contacts list
@app.route('/contacts')
def contacts():
    session = Session()
    q = session.query(Contact).order_by(Contact.created_at.desc()).all()
    return render_template('contacts_list.html', contacts=q)

# Create contact
@app.route('/contacts/new', methods=['GET', 'POST'])
def new_contact():
    session = Session()
    if request.method == 'POST':
        try:
            c = Contact(
                lead_source=request.form.get('lead_source'),
                lead_for=request.form.get('lead_for'),
                lead_priority=request.form.get('lead_priority'),
                contact_person=request.form.get('contact_person'),
                company_name=request.form.get('company_name'),
                mobile_no=request.form.get('mobile_no'),
                whatsapp_no=request.form.get('whatsapp_no'),
                email_id=request.form.get('email_id'),
                address=request.form.get('address'),
                country=request.form.get('country'),
                state=request.form.get('state'),
                city=request.form.get('city'),
                pincode=request.form.get('pincode'),
                reference_pname=request.form.get('reference_pname'),
                reference_pname_no=request.form.get('reference_pname_no'),
                estimate_amnt=request.form.get('estimate_amnt') or 0,
                followupdate=request.form.get('followupdate') or None,
                remarks=request.form.get('remarks'),
                employee=request.form.get('employee'),
                gstno=request.form.get('gstno'),
            )
            session.add(c)
            session.flush()  # get c.id

            # Auto-create a Followup row
            fup = Followup(
                contact_id=c.id,
                lead_source=c.lead_source,
                lead_for=c.lead_for,
                lead_priority=c.lead_priority,
                followup_date_nxt=c.followupdate,
                estimate_amount=c.estimate_amnt,
                lead_followup=c.remarks,
                reporting_details=c.remarks,
                status='Open',
                lead_status=c.lead_priority or 'Warm',
                lead_sub_status='New',
                fy_code=str(datetime.utcnow().year)
            )
            session.add(fup)

            # Seed history with initial details if any
            if c.remarks:
                h = FollowupHistory(
                    contact_id=c.id,
                    followup_date=c.followupdate,
                    reporting_details=c.remarks,
                    status='Open',
                    lead_status=fup.lead_status,
                    lead_sub_status='New',
                    estimate_amount=c.estimate_amnt or 0,
                )
                session.add(h)

            session.commit()
            flash('Contact created and followup initialized.', 'success')
            return redirect(url_for('contacts'))
        except SQLAlchemyError as e:
            session.rollback()
            flash(f'Error creating contact: {e}', 'danger')
    return render_template('contact_form.html', contact=None)

# Edit contact
@app.route('/contacts/<int:contact_id>/edit', methods=['GET', 'POST'])
def edit_contact(contact_id):
    session = Session()
    c = session.get(Contact, contact_id)
    if not c:
        flash('Contact not found', 'warning')
        return redirect(url_for('contacts'))
    if request.method == 'POST':
        try:
            for field in ['lead_source','lead_for','lead_priority','contact_person','company_name','mobile_no',
                          'whatsapp_no','email_id','address','country','state','city','pincode','reference_pname',
                          'reference_pname_no','remarks','employee','gstno']:
                setattr(c, field, request.form.get(field))
            c.estimate_amnt = request.form.get('estimate_amnt') or 0
            c.followupdate = request.form.get('followupdate') or None
            session.commit()
            flash('Contact updated.', 'success')
            return redirect(url_for('contacts'))
        except SQLAlchemyError as e:
            session.rollback()
            flash(f'Error updating contact: {e}', 'danger')
    return render_template('contact_form.html', contact=c)

# Delete contact
@app.route('/contacts/<int:contact_id>/delete', methods=['POST'])
def delete_contact(contact_id):
    session = Session()
    c = session.get(Contact, contact_id)
    if not c:
        flash('Contact not found', 'warning')
        return redirect(url_for('contacts'))
    try:
        session.delete(c)
        session.commit()
        flash('Contact deleted.', 'success')
    except SQLAlchemyError as e:
        session.rollback()
        flash(f'Error deleting contact: {e}', 'danger')
    return redirect(url_for('contacts'))

# Contact info + history
@app.route('/contacts/<int:contact_id>/info')
def contact_info(contact_id):
    session = Session()
    c = session.get(Contact, contact_id)
    if not c:
        flash('Contact not found', 'warning')
        return redirect(url_for('contacts'))
    # history newest first
    hist = session.query(FollowupHistory).filter_by(contact_id=contact_id).order_by(FollowupHistory.created_at.desc()).all()
    return render_template('contact_info.html', contact=c, history=hist)

# Followups list
@app.route('/followups')
def followups():
    session = Session()
    rows = session.query(Followup).order_by(Followup.updated_at.desc()).all()
    return render_template('followups_list.html', followups=rows)

# Update followup (append to history each time)
@app.route('/followups/<int:fup_id>/update', methods=['GET', 'POST'])
def update_followup(fup_id):
    session = Session()
    f = session.get(Followup, fup_id)
    if not f:
        flash('Followup not found', 'warning')
        return redirect(url_for('followups'))

    if request.method == 'POST':
        try:
            # Editable fields
            f.followup_date_nxt = request.form.get('followup_date_nxt') or None
            f.followup_time_nxt = request.form.get('followup_time_nxt') or None
            f.status = request.form.get('status') or f.status
            f.lead_status = request.form.get('lead_status') or f.lead_status
            f.lead_sub_status = request.form.get('lead_sub_status') or f.lead_sub_status
            f.estimate_amount = request.form.get('estimate_amount') or f.estimate_amount
            f.closed_amount = request.form.get('closed_amount') or f.closed_amount
            f.lead_followup = request.form.get('lead_followup')
            f.reporting_details = request.form.get('reporting_details')

            # Write history row
            hist = FollowupHistory(
                contact_id=f.contact_id,
                followup_date=f.followup_date_nxt,
                followup_time=f.followup_time_nxt,
                reporting_details=f.reporting_details,
                status=f.status,
                lead_status=f.lead_status,
                lead_sub_status=f.lead_sub_status,
                estimate_amount=f.estimate_amount or 0,
                closed_amount=f.closed_amount or 0,
            )
            session.add(hist)
            session.commit()
            flash('Followup updated and history recorded.', 'success')
            return redirect(url_for('followups'))
        except SQLAlchemyError as e:
            session.rollback()
            flash(f'Error updating followup: {e}', 'danger')

    # GET
    return render_template('followup_update.html', fup=f)

# Simple health check
@app.route('/health')
def health():
    try:
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
