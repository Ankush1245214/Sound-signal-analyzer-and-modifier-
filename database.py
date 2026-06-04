"""
Database integration module for Sound Signal Analyzer.

This module provides SQLite database functionality for storing audio file metadata
and processing results. It includes table creation, insertion, and retrieval functions.

USAGE:
    from database import Database
    
    db = Database('audio.db')
    db.create_tables()
    
    # Insert audio file metadata
    db.insert_audio_file('sample.wav', duration=5.5, sample_rate=44100, file_size=480000)
    
    # Insert processing results
    db.insert_processing_result(
        audio_id=1,
        dominant_frequency=440.5,
        rms_level=0.25,
        enhanced=True,
        enhanced_file='sample_enhanced.wav'
    )
    
    # Retrieve results
    results = db.get_all_results()
    for row in results:
        print(row)
"""

import sqlite3
from pathlib import Path
from typing import List, Tuple, Optional
from datetime import datetime


class Database:
    """SQLite database handler for audio analysis results."""
    
    def __init__(self, db_path: str = 'audio.db'):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.connection = None
        self.connect()
    
    def connect(self) -> None:
        """Establish database connection."""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
    
    def close(self) -> None:
        """Close database connection."""
        if self.connection:
            self.connection.close()
    
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """
        Execute SQL query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            Cursor object
        """
        return self.connection.execute(query, params)
    
    def commit(self) -> None:
        """Commit changes to database."""
        self.connection.commit()
    
    def create_tables(self) -> None:
        """Create tables for audio file metadata and processing results."""
        # AudioFiles table
        self.execute("""
            CREATE TABLE IF NOT EXISTS AudioFiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL UNIQUE,
                duration REAL NOT NULL,
                sample_rate INTEGER NOT NULL,
                channels INTEGER DEFAULT 1,
                file_size INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # ProcessingResults table
        self.execute("""
            CREATE TABLE IF NOT EXISTS ProcessingResults (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                audio_id INTEGER NOT NULL,
                dominant_frequency REAL,
                rms_level REAL,
                enhanced INTEGER DEFAULT 0,
                enhanced_file TEXT,
                enhancement_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processing_time_ms REAL,
                FOREIGN KEY (audio_id) REFERENCES AudioFiles(id)
            )
        """)
        
        self.commit()
    
    def insert_audio_file(
        self,
        filename: str,
        duration: float,
        sample_rate: int,
        file_size: int,
        channels: int = 1
    ) -> int:
        """
        Insert audio file metadata.
        
        Args:
            filename: Name of the audio file
            duration: Duration in seconds
            sample_rate: Sample rate in Hz
            file_size: File size in bytes
            channels: Number of audio channels
            
        Returns:
            ID of inserted record
        """
        cursor = self.execute(
            """
            INSERT INTO AudioFiles (filename, duration, sample_rate, channels, file_size)
            VALUES (?, ?, ?, ?, ?)
            """,
            (filename, duration, sample_rate, channels, file_size)
        )
        self.commit()
        return cursor.lastrowid
    
    def insert_processing_result(
        self,
        audio_id: int,
        dominant_frequency: float,
        rms_level: float,
        enhanced: bool = False,
        enhanced_file: Optional[str] = None,
        processing_time_ms: Optional[float] = None
    ) -> int:
        """
        Insert processing results.
        
        Args:
            audio_id: ID of the audio file
            dominant_frequency: Dominant frequency in Hz
            rms_level: RMS level of audio
            enhanced: Whether audio was enhanced
            enhanced_file: Path to enhanced audio file
            processing_time_ms: Processing time in milliseconds
            
        Returns:
            ID of inserted record
        """
        cursor = self.execute(
            """
            INSERT INTO ProcessingResults
            (audio_id, dominant_frequency, rms_level, enhanced, enhanced_file, processing_time_ms)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (audio_id, dominant_frequency, rms_level, int(enhanced), enhanced_file, processing_time_ms)
        )
        self.commit()
        return cursor.lastrowid
    
    def get_audio_file(self, file_id: int) -> Optional[dict]:
        """
        Retrieve audio file metadata.
        
        Args:
            file_id: ID of the audio file
            
        Returns:
            Dictionary with audio file data or None
        """
        cursor = self.execute(
            "SELECT * FROM AudioFiles WHERE id = ?",
            (file_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_all_audio_files(self) -> List[dict]:
        """
        Retrieve all audio files.
        
        Returns:
            List of dictionaries with audio file data
        """
        cursor = self.execute("SELECT * FROM AudioFiles ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]
    
    def get_processing_results(self, audio_id: int) -> List[dict]:
        """
        Retrieve processing results for an audio file.
        
        Args:
            audio_id: ID of the audio file
            
        Returns:
            List of dictionaries with processing results
        """
        cursor = self.execute(
            """
            SELECT * FROM ProcessingResults
            WHERE audio_id = ?
            ORDER BY enhancement_date DESC
            """,
            (audio_id,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    def get_all_results(self) -> List[dict]:
        """
        Retrieve all processing results with audio file information.
        
        Returns:
            List of dictionaries with combined audio and processing data
        """
        cursor = self.execute(
            """
            SELECT
                af.id,
                af.filename,
                af.duration,
                af.sample_rate,
                af.created_at,
                pr.dominant_frequency,
                pr.rms_level,
                pr.enhanced,
                pr.enhanced_file,
                pr.enhancement_date
            FROM AudioFiles af
            LEFT JOIN ProcessingResults pr ON af.id = pr.audio_id
            ORDER BY af.created_at DESC
            """
        )
        return [dict(row) for row in cursor.fetchall()]
    
    def get_enhanced_files(self) -> List[dict]:
        """
        Retrieve all enhanced audio files.
        
        Returns:
            List of dictionaries with enhanced file data
        """
        cursor = self.execute(
            """
            SELECT
                af.filename,
                pr.enhanced_file,
                pr.enhancement_date,
                pr.dominant_frequency
            FROM ProcessingResults pr
            JOIN AudioFiles af ON pr.audio_id = af.id
            WHERE pr.enhanced = 1 AND pr.enhanced_file IS NOT NULL
            ORDER BY pr.enhancement_date DESC
            """
        )
        return [dict(row) for row in cursor.fetchall()]
    
    def delete_audio_file(self, file_id: int) -> None:
        """
        Delete audio file and associated results.
        
        Args:
            file_id: ID of the audio file
        """
        self.execute("DELETE FROM ProcessingResults WHERE audio_id = ?", (file_id,))
        self.execute("DELETE FROM AudioFiles WHERE id = ?", (file_id,))
        self.commit()
    
    def get_statistics(self) -> dict:
        """
        Get database statistics.
        
        Returns:
            Dictionary with database statistics
        """
        total_files = self.execute("SELECT COUNT(*) as count FROM AudioFiles").fetchone()['count']
        total_results = self.execute("SELECT COUNT(*) as count FROM ProcessingResults").fetchone()['count']
        enhanced_count = self.execute(
            "SELECT COUNT(*) as count FROM ProcessingResults WHERE enhanced = 1"
        ).fetchone()['count']
        
        return {
            'total_audio_files': total_files,
            'total_processing_results': total_results,
            'enhanced_files': enhanced_count
        }


# Example usage and SQL queries
if __name__ == "__main__":
    # Initialize database
    db = Database('audio.db')
    db.create_tables()
    
    # Example: Insert audio file
    audio_id = db.insert_audio_file(
        filename='sample.wav',
        duration=5.5,
        sample_rate=44100,
        file_size=480000,
        channels=1
    )
    print(f"Inserted audio file with ID: {audio_id}")
    
    # Example: Insert processing result
    result_id = db.insert_processing_result(
        audio_id=audio_id,
        dominant_frequency=440.5,
        rms_level=0.25,
        enhanced=True,
        enhanced_file='sample_enhanced.wav',
        processing_time_ms=125.5
    )
    print(f"Inserted processing result with ID: {result_id}")
    
    # Example: Retrieve all results
    results = db.get_all_results()
    print("\nAll Processing Results:")
    for row in results:
        print(row)
    
    # Example: Get statistics
    stats = db.get_statistics()
    print(f"\nDatabase Statistics: {stats}")
    
    # Example: Retrieve enhanced files
    enhanced = db.get_enhanced_files()
    print("\nEnhanced Files:")
    for row in enhanced:
        print(row)
    
    # Close connection
    db.close()
