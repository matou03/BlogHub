-- 先删除旧的外键约束（如果存在）
ALTER TABLE comments DROP FOREIGN KEY IF EXISTS comments_ibfk_3;

-- 重新添加带 CASCADE 的外键
ALTER TABLE comments
ADD CONSTRAINT comments_parent_fk
FOREIGN KEY (parent_id) REFERENCES comments(id) ON DELETE CASCADE;