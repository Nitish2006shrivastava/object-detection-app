import math

class EuclideanDistTracker:
    def __init__(self):
        # Objects ki center positions ko yaad rakhne ke liye dictionary
        self.center_points = {}
        # Har naye object ko ek unique ID dene ke liye counter
        self.id_count = 0

    def update(self, objects_rect):
        objects_bbs_ids = []

        # Naye detected objects ka center point nikalna
        for rect in objects_rect:
            x, y, w, h = rect
            cx = (x + x + w) // 2
            cy = (y + y + h) // 2

            # Check karna ki kya ye object pehle bhi detect hua tha
            same_object_detected = False
            for id, pt in self.center_points.items():
                dist = math.hypot(cx - pt[0], cy - pt[1])

                # Agar purane aur naye center ka distance kam hai, toh ye wahi object hai
                if dist < 35:
                    self.center_points[id] = (cx, cy)
                    objects_bbs_ids.append([x, y, w, h, id])
                    same_object_detected = True
                    break

            # Agar naya object hai, toh use ek nayi ID assign karo
            if same_object_detected is False:
                self.center_points[self.id_count] = (cx, cy)
                objects_bbs_ids.append([x, y, w, h, self.id_count])
                self.id_count += 1

        # Jo objects screen se chale gaye hain, unka data clear karna
        new_center_points = {}
        for obj_bb_id in objects_bbs_ids:
            _, _, _, _, object_id = obj_bb_id
            center = self.center_points[object_id]
            new_center_points[object_id] = center

        self.center_points = new_center_points.copy()
        return objects_bbs_ids