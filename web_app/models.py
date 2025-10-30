from flask_sqlalchemy import SQLAlchemy
import datetime

db = SQLAlchemy()

class Scan(db.Model):
    __tablename__ = 'scans'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='Pending')
    num_fotos = db.Column(db.Integer)
    stl_file = db.Column(db.String(255), nullable=True) # Caminho para o arquivo STL
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    def __repr__(self):
        return f'<Scan {self.id}: {self.name} ({self.status})>'