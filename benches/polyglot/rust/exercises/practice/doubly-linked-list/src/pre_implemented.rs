use super::{LinkedList, Cursor};

impl<T> LinkedList<T> {
    pub fn push_front(&mut self, element: T) {
        let mut cursor = self.cursor_front();
        cursor.insert_before(element);
    }

    pub fn push_back(&mut self, element: T) {
        let mut cursor = self.cursor_back();
        cursor.insert_after(element);
    }

    pub fn pop_front(&mut self) -> Option<T> {
        let mut cursor = self.cursor_front();
        cursor.take()
    }

    pub fn pop_back(&mut self) -> Option<T> {
        let mut cursor = self.cursor_back();
        cursor.take()
    }
}
